/*
 * 1001 Spikes Simplified Chinese localization hooks.
 *
 * Loaded as an app-local dinput8.dll proxy.  It installs:
 *   - text-entry hooks on the two central text functions, replacing the
 *     English string argument with a translated UTF-8 string;
 *   - glyph-decode hooks in those functions so UTF-8 sequences are mapped to
 *     the extended CJK glyph sets installed in Resources/Images/Fonts;
 *   - a hook on the cutscene-command parser so Text= payloads are translated
 *     before the engine wraps them into lines (dynamic ending messages).
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "hook_stubs.h"

#define GAME_RVA_DRAW_TEXT   0x0b6bc0
#define GAME_RVA_TEXT_WIDTH  0x0b7040
#define GAME_RVA_DRAW_GLYPH  0x0b6c42
#define GAME_RVA_WIDTH_GLYPH 0x0b7079
#define GAME_RVA_CUTSCENE_CMD 0x080130

#define GLYPH_DECODE_PH 0x11111111u
#define GLYPH_NEXT_PH   0x22222222u
#define GLYPH_TAG_PH    0x33333333u
#define GLYPH_NORMAL_PH 0x44444444u
#define GP_FLAG_PH      0x55555551u
#define GP_OBJ_PH       0x55555552u
#define GP_NORMAL_PH    0x66666661u
#define GP_RETURN_PH    0x66666662u
#define GP_XINPUT_PH    0x66666663u
#define GP2_FLAG_PH     0x77777771u
#define GP2_OBJ_PH      0x77777772u
#define GP2_NORMAL_PH   0x88888881u
#define GP2_FLAGZERO_PH 0x88888882u
#define GP2_RETURN_PH   0x88888883u

static const unsigned char expect_draw[6]  = {0x55, 0x8b, 0xec, 0x83, 0xe4, 0xf8};
static const unsigned char expect_width[6] = {0x55, 0x8b, 0xec, 0x83, 0xec, 0x64};
static const unsigned char expect_cutscene[6] = {0x55, 0x8b, 0xec, 0x51, 0x56, 0x57};
static const unsigned char expect_draw_glyph[5]  = {0x0f, 0xb6, 0xd8, 0x83, 0xeb};
static const unsigned char expect_width_glyph[5] = {0x0f, 0xb6, 0xd0, 0x83, 0xea};

static unsigned char *game_base;
static unsigned int g_next_text_ptr;
static const char *translate_draw(const char *s);
static const char *translate_width(const char *s);
static const char *translate_cutscene_command(const char *cmd);
static void write_diag(const char *msg);

/* ------------------------------------------------------------------ */
/* diagnostics                                                         */
/* ------------------------------------------------------------------ */
#if LOG_STRINGS
static void write_diag(const char *msg)
{
    FILE *f = fopen("spikes_zh_hook.log", "a");
    if (f) {
        fputs(msg, f);
        fputc('\n', f);
        fclose(f);
    }
}
#else
static void write_diag(const char *msg)
{
    (void)msg;
}
#endif

/* ------------------------------------------------------------------ */
/* UTF-8 / glyph map                                                   */
/* ------------------------------------------------------------------ */
static unsigned int *g_map_cp = NULL;
static unsigned short *g_map_gid = NULL;
static int g_map_count = 0;
static int g_map_loaded = 0;

static void load_map(void)
{
    unsigned char hdr[8];
    int i;
    FILE *f;
    if (g_map_loaded) return;
    g_map_loaded = 1;
    f = fopen("Resources/zh/zh_map.bin", "rb");
    if (!f) { write_diag("map: cannot open Resources/zh/zh_map.bin"); return; }
    if (fread(hdr, 1, 8, f) != 8 || memcmp(hdr, "ZHM1", 4) != 0) {
        fclose(f); write_diag("map: bad header"); return;
    }
    g_map_count = (int)(hdr[4] | (hdr[5] << 8) | (hdr[6] << 16) | (hdr[7] << 24));
    if (g_map_count <= 0 || g_map_count > 60000) {
        fclose(f); g_map_count = 0; write_diag("map: bad count"); return;
    }
    g_map_cp = (unsigned int *)malloc(sizeof(unsigned int) * g_map_count);
    g_map_gid = (unsigned short *)malloc(sizeof(unsigned short) * g_map_count);
    if (!g_map_cp || !g_map_gid) {
        fclose(f); g_map_count = 0; write_diag("map: out of memory"); return;
    }
    for (i = 0; i < g_map_count; i++) {
        unsigned char e[6];
        if (fread(e, 1, 6, f) != 6) { g_map_count = i; break; }
        g_map_cp[i] = (unsigned int)e[0] | ((unsigned int)e[1] << 8) |
                      ((unsigned int)e[2] << 16) | ((unsigned int)e[3] << 24);
        g_map_gid[i] = (unsigned short)(e[4] | (e[5] << 8));
    }
    fclose(f);
}

static unsigned int map_lookup(unsigned int cp)
{
    int lo = 0, hi;
    if (!g_map_loaded) load_map();
    hi = g_map_count - 1;
    while (lo <= hi) {
        int mid = (lo + hi) >> 1;
        if (g_map_cp[mid] == cp) return g_map_gid[mid];
        if (g_map_cp[mid] < cp) lo = mid + 1; else hi = mid - 1;
    }
    return 31; /* ASCII '?' */
}

/* Called by the glyph hooks.  Returns the glyph index; updates the global
 * next-text pointer. */
static unsigned int decode_cjk(const unsigned char *p)
{
    unsigned int cp;
    int len;

    if ((p[0] & 0xe0) == 0xc0) {
        len = 2; cp = ((unsigned int)(p[0] & 0x1f) << 6) | (p[1] & 0x3f);
    } else if ((p[0] & 0xf0) == 0xe0) {
        len = 3; cp = ((unsigned int)(p[0] & 0x0f) << 12) |
                      ((unsigned int)(p[1] & 0x3f) << 6) | (p[2] & 0x3f);
    } else if ((p[0] & 0xf8) == 0xf0) {
        len = 4; cp = ((unsigned int)(p[0] & 0x07) << 18) |
                      ((unsigned int)(p[1] & 0x3f) << 12) |
                      ((unsigned int)(p[2] & 0x3f) << 6) | (p[3] & 0x3f);
    } else {
        len = 1; cp = p[0];
    }
    g_next_text_ptr = (unsigned int)(p + len);
    return map_lookup(cp);
}

/* ------------------------------------------------------------------ */
/* translation table                                                   */
/* ------------------------------------------------------------------ */
#define MAX_EXACT 4096
#define MAX_PATTERNS 64
#define HASH_SIZE 8192

static char *g_en[MAX_EXACT];
static char *g_zh[MAX_EXACT];
static int g_exact_count = 0;
static int g_hash[HASH_SIZE];

static char *g_pat_en[MAX_PATTERNS];
static char *g_pat_zh[MAX_PATTERNS];
static int g_pat_count = 0;

static int g_trans_loaded = 0;

static char *xstrdup(const char *s)
{
    size_t n = strlen(s) + 1;
    char *p = (char *)malloc(n);
    if (p) memcpy(p, s, n);
    return p;
}

static unsigned int hash_string(const char *s)
{
    unsigned int h = 2166136261u;
    while (*s) {
        h ^= (unsigned char)*s++;
        h *= 16777619u;
    }
    return h;
}

static void hash_insert(int idx)
{
    unsigned int h = hash_string(g_en[idx]) & (HASH_SIZE - 1);
    while (g_hash[h] >= 0) h = (h + 1) & (HASH_SIZE - 1);
    g_hash[h] = idx;
}

static const char *lookup_exact_raw(const char *s)
{
    unsigned int h = hash_string(s) & (HASH_SIZE - 1);
    while (g_hash[h] >= 0) {
        int idx = g_hash[h];
        if (strcmp(g_en[idx], s) == 0) return g_zh[idx];
        h = (h + 1) & (HASH_SIZE - 1);
    }
    return NULL;
}

static const char *lookup_exact(const char *s)
{
    const char *r;
    char buf[512];
    size_t n;
    if (!s || !*s) return NULL;
    r = lookup_exact_raw(s);
    if (r) return r;
    /* Some engine strings carry trailing spaces.  Try a trimmed form. */
    n = strlen(s);
    if (n > 0 && n < sizeof(buf)) {
        while (n > 0 && (s[n - 1] == ' ' || s[n - 1] == '\t')) n--;
        if (n < strlen(s)) {
            memcpy(buf, s, n);
            buf[n] = 0;
            r = lookup_exact_raw(buf);
            if (r) return r;
        }
    }
    return NULL;
}

static void load_translations(void)
{
    FILE *f;
    char line[8192];
    int i;

    if (g_trans_loaded) return;
    g_trans_loaded = 1;
    for (i = 0; i < HASH_SIZE; i++) g_hash[i] = -1;

    f = fopen("Resources/zh/translations.tsv", "rb");
    if (!f) { write_diag("trans: cannot open Resources/zh/translations.tsv"); return; }
    /* skip header line */
    if (!fgets(line, sizeof(line), f)) { fclose(f); return; }
    while (fgets(line, sizeof(line), f)) {
        char *p, *type, *en, *zh, *tab;
        size_t len = strlen(line);
        while (len > 0 && (line[len - 1] == '\n' || line[len - 1] == '\r')) line[--len] = 0;
        if (len == 0) continue;
        type = line;
        tab = strchr(type, '\t');
        if (!tab) continue;
        *tab = 0;
        en = tab + 1;
        tab = strchr(en, '\t');
        if (!tab) continue;
        *tab = 0;
        zh = tab + 1;
        if (type[0] == 'E') {
            if (g_exact_count >= MAX_EXACT) break;
            g_en[g_exact_count] = xstrdup(en);
            g_zh[g_exact_count] = xstrdup(zh);
            if (g_en[g_exact_count] && g_zh[g_exact_count]) {
                hash_insert(g_exact_count);
                g_exact_count++;
            }
        } else if (type[0] == 'P') {
            if (g_pat_count >= MAX_PATTERNS) continue;
            g_pat_en[g_pat_count] = xstrdup(en);
            g_pat_zh[g_pat_count] = xstrdup(zh);
            if (g_pat_en[g_pat_count] && g_pat_zh[g_pat_count]) g_pat_count++;
        }
    }
    fclose(f);
}

/* Match an English format template against a formatted string.
 * Only %s and %d are supported.  Captures point into the input string. */
static int match_template(const char *pat, const char *in,
                          char *cap_type, const char **cap_ptr, int *cap_len,
                          int *out_n)
{
    const char *p = pat;
    const char *s = in;
    int n = 0;

    while (1) {
        const char *pct = strchr(p, '%');
        int litlen = pct ? (int)(pct - p) : (int)strlen(p);
        if (litlen > 0) {
            if (strncmp(s, p, litlen) != 0) return 0;
            s += litlen;
        }
        if (!pct) {
            if (*s != 0) return 0;
            *out_n = n;
            return 1;
        }
        if (n >= 8) return 0;
        if (pct[1] == 's') {
            const char *after = pct + 2;
            const char *nextpct = strchr(after, '%');
            int dlen = nextpct ? (int)(nextpct - after) : (int)strlen(after);
            if (dlen == 0) {
                cap_type[n] = 's';
                cap_ptr[n] = s;
                cap_len[n] = (int)strlen(s);
                n++;
                s += strlen(s);
            } else {
                char delim[1024];
                const char *found;
                if (dlen >= (int)sizeof(delim)) return 0;
                memcpy(delim, after, dlen);
                delim[dlen] = 0;
                found = strstr(s, delim);
                if (!found) return 0;
                cap_type[n] = 's';
                cap_ptr[n] = s;
                cap_len[n] = (int)(found - s);
                n++;
                s = found;
            }
            p = pct + 2;
        } else if (pct[1] == 'd') {
            const char *start = s;
            if (*s == '-') s++;
            if (*s < '0' || *s > '9') return 0;
            while (*s >= '0' && *s <= '9') s++;
            cap_type[n] = 'd';
            cap_ptr[n] = start;
            cap_len[n] = (int)(s - start);
            n++;
            p = pct + 2;
        } else {
            return 0;
        }
    }
}

static int append_mem(char *out, int *pos, int outsz, const char *s, int len)
{
    if (*pos + len + 1 > outsz) return 0;
    memcpy(out + *pos, s, len);
    *pos += len;
    return 1;
}

/* Build a Chinese string from a template and the captures.  %d and %s are
 * substituted by type, so Chinese word order may differ from English. */
static int build_template(const char *tmpl,
                          char *cap_type, const char **cap_ptr, int *cap_len, int ncap,
                          char *out, int outsz)
{
    int i = 0, pos = 0;
    int si = 0, di = 0;

    while (tmpl[i]) {
        if (tmpl[i] == '%' && (tmpl[i + 1] == 's' || tmpl[i + 1] == 'd')) {
            char want = tmpl[i + 1];
            int k = (want == 's') ? si : di;
            int found = 0;
            while (k < ncap) {
                if (cap_type[k] == want) { found = 1; break; }
                k++;
            }
            if (found) {
                if (!append_mem(out, &pos, outsz, cap_ptr[k], cap_len[k])) return 0;
                if (want == 's') si = k + 1; else di = k + 1;
            }
            i += 2;
        } else {
            if (pos + 1 >= outsz) return 0;
            out[pos++] = tmpl[i++];
        }
    }
    if (pos < outsz) out[pos] = 0;
    return 1;
}

#define RING_SLOTS 16
#define RING_SIZE 4096
static char g_ring[RING_SLOTS][RING_SIZE];
static int g_ring_next = 0;

static char *ring_alloc(void)
{
    char *p = g_ring[g_ring_next];
    g_ring_next = (g_ring_next + 1) % RING_SLOTS;
    p[0] = 0;
    return p;
}

static int has_non_ascii(const char *s)
{
    while (*s) {
        if ((unsigned char)*s >= 0x80) return 1;
        s++;
    }
    return 0;
}

static const char *translate_string(const char *s)
{
    const char *r;
    int i;
    if (!s || !*s) return s;
    if (!g_trans_loaded) load_translations();

    r = lookup_exact(s);
    if (r) return r;

    /* Patterns are ASCII-only; skip them for already-Chinese text. */
    if (has_non_ascii(s)) return s;

    for (i = 0; i < g_pat_count; i++) {
        char cap_type[8];
        const char *cap_ptr[8];
        int cap_len[8];
        int ncap = 0, j;
        char *out;
        if (!match_template(g_pat_en[i], s, cap_type, cap_ptr, cap_len, &ncap)) continue;

        /* Translate captured %s values through the exact dictionary. */
        for (j = 0; j < ncap; j++) {
            char tmp[1024];
            const char *tr;
            if (cap_type[j] != 's') continue;
            if (cap_len[j] >= (int)sizeof(tmp)) continue;
            memcpy(tmp, cap_ptr[j], cap_len[j]);
            tmp[cap_len[j]] = 0;
            tr = lookup_exact(tmp);
            if (tr) { cap_ptr[j] = tr; cap_len[j] = (int)strlen(tr); }
        }
        out = ring_alloc();
        if (build_template(g_pat_zh[i], cap_type, cap_ptr, cap_len, ncap, out, RING_SIZE))
            return out;
    }
    return s;
}

/* Translate the Text= payload of an in-engine cutscene command.

 * Cutscene commands are parsed by the game before the text is wrapped into
 * lines.  Translating the payload here lets the engine's own line wrapping and
 * renderer handle the Chinese text, including dynamically generated ending
 * messages that never exist in a .ctf file. */
static const char *translate_cutscene_command(const char *cmd)
{
    const char *text;
    const char *semi;
    const char *tr;
    char payload[4096];
    char *out;
    size_t prefix_len, payload_len, tail_len, tr_len, total;

    if (!cmd || !*cmd) return cmd;
    text = strstr(cmd, "Text=");
    if (!text) return cmd;
    text += 5;
    semi = strchr(text, ';');
    payload_len = semi ? (size_t)(semi - text) : strlen(text);
    if (payload_len == 0 || payload_len >= sizeof(payload)) return cmd;
    memcpy(payload, text, payload_len);
    payload[payload_len] = 0;

    tr = translate_string(payload);
    if (!tr || tr == payload) return cmd;
    tr_len = strlen(tr);
    prefix_len = (size_t)(text - cmd);
    tail_len = semi ? strlen(semi) : 0;
    total = prefix_len + tr_len + tail_len + 1;

    out = (char *)malloc(total);
    if (!out) return cmd;
    memcpy(out, cmd, prefix_len);
    memcpy(out + prefix_len, tr, tr_len);
    if (tail_len) memcpy(out + prefix_len + tr_len, semi, tail_len);
    out[prefix_len + tr_len + tail_len] = 0;
    return out;
}

/* ------------------------------------------------------------------ */
/* hooks                                                               */
/* ------------------------------------------------------------------ */
static void patch_abs_value(unsigned char *buf, int len, unsigned int oldval, unsigned int newval)
{
    int i;
    for (i = 0; i + 4 <= len; i++) {
        if (*(unsigned int *)(buf + i) == oldval) {
            *(unsigned int *)(buf + i) = newval;
            i += 3;
        }
    }
}

static int install_entry_hook(DWORD rva,
                              const unsigned char *stub, int stub_len,
                              int patch_off, int cont_off, DWORD cont_rva,
                              const unsigned char *expect, int expect_len,
                              int kind)
{
    unsigned char *target = game_base + rva;
    unsigned char *cave;
    DWORD old_protect, new_protect;

    if (memcmp(target, expect, expect_len) != 0) {
        write_diag(kind == 1 ? "hook: draw signature mismatch" :
                   kind == 2 ? "hook: cutscene signature mismatch" :
                               "hook: width signature mismatch");
        return 0;
    }
    cave = (unsigned char *)VirtualAlloc(NULL, stub_len, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
    if (!cave) { write_diag("hook: VirtualAlloc failed"); return 0; }
    memcpy(cave, stub, stub_len);
    *(unsigned int *)(cave + patch_off) = (unsigned int)(kind == 1 ? translate_draw :
                                                           kind == 2 ? translate_cutscene_command :
                                                                       translate_width);
    *(unsigned int *)(cave + cont_off) = (unsigned int)(game_base + cont_rva);

    if (!VirtualProtect(target, 5, PAGE_EXECUTE_READWRITE, &old_protect)) {
        write_diag("hook: VirtualProtect failed");
        return 0;
    }
    target[0] = 0xE9;
    *(unsigned int *)(target + 1) = (unsigned int)cave - ((unsigned int)target + 5);
    VirtualProtect(target, 5, old_protect, &new_protect);
    FlushInstructionCache(GetCurrentProcess(), target, 5);
    write_diag(kind == 1 ? "hook: draw installed" :
               kind == 2 ? "hook: cutscene installed" :
                           "hook: width installed");
    return 1;
}

static int install_glyph_hook(DWORD rva, const unsigned char *stub, int stub_len,
                              const unsigned char *expect, int expect_len,
                              DWORD tag_rva, DWORD normal_rva)
{
    unsigned char *target = game_base + rva;
    unsigned char *cave;
    DWORD old_protect, new_protect;

    if (memcmp(target, expect, expect_len) != 0) {
        write_diag("hook: glyph signature mismatch");
        return 0;
    }
    cave = (unsigned char *)VirtualAlloc(NULL, stub_len, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
    if (!cave) { write_diag("hook: glyph VirtualAlloc failed"); return 0; }
    memcpy(cave, stub, stub_len);
    patch_abs_value(cave, stub_len, GLYPH_DECODE_PH, (unsigned int)decode_cjk);
    patch_abs_value(cave, stub_len, GLYPH_NEXT_PH, (unsigned int)&g_next_text_ptr);
    patch_abs_value(cave, stub_len, GLYPH_TAG_PH, (unsigned int)(game_base + tag_rva));
    patch_abs_value(cave, stub_len, GLYPH_NORMAL_PH, (unsigned int)(game_base + normal_rva));

    if (!VirtualProtect(target, 5, PAGE_EXECUTE_READWRITE, &old_protect)) {
        write_diag("hook: glyph VirtualProtect failed");
        return 0;
    }
    target[0] = 0xE9;
    *(unsigned int *)(target + 1) = (unsigned int)cave - ((unsigned int)target + 5);
    VirtualProtect(target, 5, old_protect, &new_protect);
    FlushInstructionCache(GetCurrentProcess(), target, 5);
    write_diag("hook: glyph installed");
    return 1;
}

static int install_gamepad_guard(void)
{
    unsigned char *target = game_base + 0x0d4fd0;
    unsigned char *cave;
    DWORD old_protect, new_protect;

    /* The cmp operand is an absolute address and is relocated under ASLR, so
     * compare the opcode bytes and the runtime target address. */
    if (target[0] != 0x80 || target[1] != 0x3d || target[6] != 0x00 ||
        *(unsigned int *)(target + 2) != (unsigned int)(game_base + 0x12848f)) {
        write_diag("guard: signature mismatch");
        return 0;
    }
    cave = (unsigned char *)VirtualAlloc(NULL, STUB_GAMEPAD_GUARD_LEN,
                                         MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
    if (!cave) { write_diag("guard: VirtualAlloc failed"); return 0; }
    memcpy(cave, stub_gamepad_guard, STUB_GAMEPAD_GUARD_LEN);
    patch_abs_value(cave, STUB_GAMEPAD_GUARD_LEN, GP_FLAG_PH, (unsigned int)(game_base + 0x12848f));
    patch_abs_value(cave, STUB_GAMEPAD_GUARD_LEN, GP_OBJ_PH, (unsigned int)(game_base + 0x125644));
    patch_abs_value(cave, STUB_GAMEPAD_GUARD_LEN, GP_NORMAL_PH, (unsigned int)(game_base + 0x0d4fdd));
    patch_abs_value(cave, STUB_GAMEPAD_GUARD_LEN, GP_RETURN_PH, (unsigned int)(game_base + 0x0d513f));
    patch_abs_value(cave, STUB_GAMEPAD_GUARD_LEN, GP_XINPUT_PH, (unsigned int)(game_base + 0x0d5012));
    if (!VirtualProtect(target, 5, PAGE_EXECUTE_READWRITE, &old_protect)) {
        write_diag("guard: VirtualProtect failed");
        return 0;
    }
    target[0] = 0xE9;
    *(unsigned int *)(target + 1) = (unsigned int)cave - ((unsigned int)target + 5);
    VirtualProtect(target, 5, old_protect, &new_protect);
    FlushInstructionCache(GetCurrentProcess(), target, 5);
    write_diag("guard: gamepad installed");
    return 1;
}

static int install_gamepad_guard2(void)
{
    unsigned char *target = game_base + 0x0baf83;
    unsigned char *cave;
    DWORD old_protect, new_protect;

    if (target[0] != 0x80 || target[1] != 0x3d || target[6] != 0x00 ||
        *(unsigned int *)(target + 2) != (unsigned int)(game_base + 0x12848f)) {
        write_diag("guard2: signature mismatch");
        return 0;
    }
    cave = (unsigned char *)VirtualAlloc(NULL, STUB_GAMEPAD_GUARD2_LEN,
                                         MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
    if (!cave) { write_diag("guard2: VirtualAlloc failed"); return 0; }
    memcpy(cave, stub_gamepad_guard2, STUB_GAMEPAD_GUARD2_LEN);
    patch_abs_value(cave, STUB_GAMEPAD_GUARD2_LEN, GP2_FLAG_PH, (unsigned int)(game_base + 0x12848f));
    patch_abs_value(cave, STUB_GAMEPAD_GUARD2_LEN, GP2_OBJ_PH, (unsigned int)(game_base + 0x125644));
    patch_abs_value(cave, STUB_GAMEPAD_GUARD2_LEN, GP2_NORMAL_PH, (unsigned int)(game_base + 0x0baf90));
    patch_abs_value(cave, STUB_GAMEPAD_GUARD2_LEN, GP2_FLAGZERO_PH, (unsigned int)(game_base + 0x0bb0ec));
    patch_abs_value(cave, STUB_GAMEPAD_GUARD2_LEN, GP2_RETURN_PH, (unsigned int)(game_base + 0x0bb10a));
    if (!VirtualProtect(target, 5, PAGE_EXECUTE_READWRITE, &old_protect)) {
        write_diag("guard2: VirtualProtect failed");
        return 0;
    }
    target[0] = 0xE9;
    *(unsigned int *)(target + 1) = (unsigned int)cave - ((unsigned int)target + 5);
    VirtualProtect(target, 5, old_protect, &new_protect);
    FlushInstructionCache(GetCurrentProcess(), target, 5);
    write_diag("guard2: gamepad installed");
    return 1;
}

static void install_hooks(void)
{
    game_base = (unsigned char *)GetModuleHandleA(NULL);
    if (!game_base) return;
    install_entry_hook(GAME_RVA_DRAW_TEXT, stub_draw, STUB_DRAW_LEN,
                       STUB_DRAW_PATCH_OFF, STUB_DRAW_CONT_OFF, GAME_RVA_DRAW_TEXT + 6,
                       expect_draw, 6, 1);
    install_entry_hook(GAME_RVA_TEXT_WIDTH, stub_width, STUB_WIDTH_LEN,
                       STUB_WIDTH_PATCH_OFF, STUB_WIDTH_CONT_OFF, GAME_RVA_TEXT_WIDTH + 6,
                       expect_width, 6, 0);
    install_entry_hook(GAME_RVA_CUTSCENE_CMD, stub_cutscene, STUB_CUTSCENE_LEN,
                       STUB_CUTSCENE_PATCH_OFF, STUB_CUTSCENE_CONT_OFF,
                       GAME_RVA_CUTSCENE_CMD + 6, expect_cutscene, 6, 2);
    install_glyph_hook(GAME_RVA_DRAW_GLYPH, stub_draw_glyph, STUB_DRAW_GLYPH_LEN,
                       expect_draw_glyph, 5, 0x0b6c4c, 0x0b6c93);
    install_glyph_hook(GAME_RVA_WIDTH_GLYPH, stub_width_glyph, STUB_WIDTH_GLYPH_LEN,
                       expect_width_glyph, 5, 0x0b7086, 0x0b70c5);
    install_gamepad_guard();
    install_gamepad_guard2();
}

/* ------------------------------------------------------------------ */
/* dinput8 proxy export                                                */
/* ------------------------------------------------------------------ */
typedef HRESULT (WINAPI *DirectInput8Create_t)(HINSTANCE, DWORD, const void *, void **, void *);
typedef UINT (WINAPI *GetSystemWow64DirectoryA_t)(LPSTR, UINT);
static DirectInput8Create_t real_direct_input8_create = NULL;
static HMODULE real_dinput8_module = NULL;
static HMODULE self_module = NULL;
static int dic_call_count = 0;

/* Loading "dinput8.dll" again would just return our own proxy module.  Copy
 * the real 32-bit system DLL to a uniquely named temp file and load that, so
 * the loader treats it as a different module. */
static HMODULE load_real_dinput8(void)
{
    char src[MAX_PATH], tmpdir[MAX_PATH], tmpfile[MAX_PATH];
    HMODULE mod = NULL;
    GetSystemWow64DirectoryA_t wow64;
    int i;

    if (GetTempPathA(MAX_PATH, tmpdir) == 0) return NULL;
    if (GetTempFileNameA(tmpdir, "zhd", 0, tmpfile) == 0) return NULL;

    wow64 = (GetSystemWow64DirectoryA_t)GetProcAddress(GetModuleHandleA("kernel32.dll"), "GetSystemWow64DirectoryA");

    for (i = 0; i < 2; i++) {
        src[0] = 0;
        if (i == 0 && wow64 && wow64(src, MAX_PATH) > 0) {
            strcat(src, "\\dinput8.dll");
        } else if (i == 1 && GetSystemDirectoryA(src, MAX_PATH)) {
            strcat(src, "\\dinput8.dll");
        } else {
            continue;
        }
        if (!CopyFileA(src, tmpfile, FALSE)) continue;
        mod = LoadLibraryA(tmpfile);
        if (mod && mod != self_module) {
            write_diag("proxy: real dinput8 copied and loaded");
            DeleteFileA(tmpfile);
            return mod;
        }
        if (mod) { FreeLibrary(mod); mod = NULL; }
    }

    /* Last resort: system32-only search, rejected if it returns our module. */
    mod = LoadLibraryExA("dinput8.dll", NULL, 0x00000800 /* LOAD_LIBRARY_SEARCH_SYSTEM32 */);
    if (mod == self_module && mod) { FreeLibrary(mod); mod = NULL; }
    if (mod) write_diag("proxy: real dinput8 via SEARCH_SYSTEM32");
    else write_diag("proxy: could not load real dinput8");
    return mod;
}

__declspec(dllexport) HRESULT WINAPI DirectInput8Create(HINSTANCE hinst, DWORD version,
                                                        const void *riid, void **out,
                                                        void *punk_outer)
{
    HRESULT hr;
    int first = (dic_call_count == 0);
    dic_call_count++;
    if (first) write_diag("proxy: DirectInput8Create first call");
    if (!real_direct_input8_create) {
        real_dinput8_module = load_real_dinput8();
        if (real_dinput8_module)
            real_direct_input8_create = (DirectInput8Create_t)GetProcAddress(real_dinput8_module, "DirectInput8Create");
    }
    if (real_direct_input8_create) {
        char msg[160];
        hr = real_direct_input8_create(hinst, version, riid, out, punk_outer);
        if (first) {
            sprintf(msg, "proxy: DirectInput8Create hr=%08X out=%08X",
                    (unsigned int)hr, (unsigned int)(out ? *out : 0));
            write_diag(msg);
        }
        return hr;
    }
    write_diag("proxy: no real DirectInput8Create");
    return (HRESULT)0x80004005L;
}

/* ------------------------------------------------------------------ */
/* text hooks called from the entry stubs                              */
/* ------------------------------------------------------------------ */
#if LOG_STRINGS
#define LOG_TABLE_SIZE 32768
static char *log_table[LOG_TABLE_SIZE];
static FILE *log_file = NULL;
static int log_init_done = 0;

static void log_string(const char *s)
{
    unsigned int h;
    char *copy;
    if (!s || !*s) return;
    if (!log_init_done) {
        log_init_done = 1;
        log_file = fopen("spikes_zh_strings.log", "a");
    }
    if (!log_file) return;
    h = hash_string(s) & (LOG_TABLE_SIZE - 1);
    while (log_table[h]) {
        if (strcmp(log_table[h], s) == 0) return;
        h = (h + 1) & (LOG_TABLE_SIZE - 1);
    }
    copy = xstrdup(s);
    if (!copy) return;
    log_table[h] = copy;
    for (; *s; s++) {
        if (*s == '\n') fputs("\\n", log_file);
        else if (*s == '\r') fputs("\\r", log_file);
        else if (*s == '\t') fputs("\\t", log_file);
        else fputc((unsigned char)*s, log_file);
    }
    fputc('\n', log_file);
    fflush(log_file);
}
#endif

static const char *translate_draw(const char *s)
{
    const char *r = translate_string(s);
#if LOG_STRINGS
    /* Log strings that were not translated and are ASCII-only: these are the
     * remaining English UI strings / key labels. */
    if (r == s && !has_non_ascii(s)) log_string(s);
#endif
    return r;
}

static const char *translate_width(const char *s)
{
    return translate_string(s);
}

/* ------------------------------------------------------------------ */
/* entry point                                                         */
/* ------------------------------------------------------------------ */
BOOL WINAPI DllMain(HINSTANCE instance, DWORD reason, LPVOID reserved)
{
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) {
        self_module = instance;
        write_diag("DllMain attach");
        install_hooks();
    }
    return TRUE;
}
