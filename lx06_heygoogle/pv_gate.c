/* LX06 / armhf Porcupine 待机唤醒守护
 * 用法: pv_gate <lib.so> <mode:3|4|19> <model.pv> <sens> <ppn> <logfile>
 *   stdin 喂 16k 单声道 s16le 原始帧；命中后向 logfile 追加 "<ms>@hey google" 并驻留等待被父进程 kill。
 *   启动时写 "<ms>@__STARTED__"（与 open-xiaoai kws 日志格式一致，gate.sh 据此轮询）。
 */
typedef unsigned int u32;
typedef unsigned long usize;

extern void *dlopen(const char *, int);
extern void *dlsym(void *, const char *);
extern char *dlerror(void);
extern int open(const char *, int, ...);
extern long read(int, void *, usize);
extern long write(int, const void *, usize);
extern int close(int);
extern int printf(const char *, ...);
extern void exit(int);
extern long time(long *);
extern int pause(void);
extern int gettimeofday(void *, void *);
extern int fflush(void *);
extern int snprintf(char *, usize, const char *, ...);

typedef int (*init3_t)(const char *, const char *, int, const char *const *, const float *, void **);
typedef int (*init19_t)(const char *, int, const char *const *, const float *, void **);
typedef int (*init4_t)(const char *, const char *, const char *, int, const char *const *, const float *, void **);
typedef int (*process_t)(void *, const short *, int *);
typedef void (*delete_t)(void *);
typedef int (*int_t)(void);

static float parse_float(const char *s) {
    float v = 0, base = 10;
    int dot = 0;
    while (*s) {
        if (*s == '.') dot = 1;
        else if (*s >= '0' && *s <= '9') {
            if (!dot) v = v * 10 + (*s - '0');
            else { v += (*s - '0') / base; base *= 10; }
        }
        s++;
    }
    return v;
}

static int ulen(const char *s) { int n = 0; while (s[n]) n++; return n; }

static void logmsg(int fd, const char *text) {
    char buf[128];
    long tv[2] = {0, 0};
    gettimeofday(tv, 0);
    int n = snprintf(buf, sizeof(buf), "%ld000@%s\n", tv[0], text);
    if (n > 0) write(fd, buf, n < (int)sizeof(buf) ? (usize)n : sizeof(buf));
}

int main_c(int argc, char **argv) {
    if (argc < 7) { printf("usage: pv_gate lib mode model sens ppn log\n"); return 2; }
    const char *libpath = argv[1];
    const char *mode = argv[2];
    const char *model = argv[3];
    float sens = parse_float(argv[4]);
    const char *ppn = argv[5];
    const char *logp = argv[6];

    void *h = dlopen(libpath, 2);
    if (!h) { printf("DLOPEN_FAIL %s\n", dlerror()); return 3; }
    void *pinit = dlsym(h, "pv_porcupine_init");
    process_t pproc = (process_t)dlsym(h, "pv_porcupine_process");
    void *pframe = dlsym(h, "pv_porcupine_frame_length");
    if (!pinit || !pproc) { printf("DLSYM_FAIL\n"); return 4; }
    int flen = pframe ? ((int_t)pframe)() : 512;
    if (flen <= 0 || flen > 2048) flen = 512;

    void *obj = 0;
    const char *paths[1];
    float sensv[1];
    paths[0] = ppn;
    sensv[0] = sens;
    int st;
    if (mode[0] == '1') {
        st = ((init19_t)pinit)(model, 1, paths, sensv, &obj); /* 1.9.x: 5 参数（无 key） */
    } else if (mode[0] == '4') {
        st = ((init4_t)pinit)("x", model, "cpu", 1, paths, sensv, &obj);
    } else {
        st = ((init3_t)pinit)("x", model, 1, paths, sensv, &obj);
    }
    if (st != 0 || !obj) { printf("INIT_FAIL st=%d\n", st); return 5; }

    int logfd = open(logp, 0x241, 0644);
    if (logfd < 0) { printf("LOG_OPEN_FAIL\n"); return 6; }
    logmsg(logfd, "__STARTED__");
    printf("READY flen=%d sens=%d.%d\n", flen, (int)sens, (int)(sens * 10 + 0.5) % 10); fflush(0);

    static short buf[2048];
    for (;;) {
        long got = 0;
        long want = flen * 2;
        while (got < want) {
            long r = read(0, (char *)buf + got, (usize)(want - got));
            if (r <= 0) { printf("EOF got=%ld\n", got); return 0; }
            got += r;
        }
        int idx = -1;
        int ps = pproc(obj, buf, &idx);
        if (ps != 0) { printf("PROC_ERR=%d\n", ps); return 7; }
        if (idx >= 0) {
            logmsg(logfd, "hey google");
            printf("HIT idx=%d\n", idx); fflush(0);
            for (;;) pause();
        }
    }
}

__attribute__((naked)) void _start(void) {
    __asm__ volatile(
        "ldr r0, [sp]\n"
        "add r1, sp, #4\n"
        "bl main_c\n"
        "bl exit\n");
}
