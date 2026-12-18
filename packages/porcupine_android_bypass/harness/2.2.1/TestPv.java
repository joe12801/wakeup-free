package ai.picovoice.porcupine;

import java.io.*;

public class TestPv {
    static byte[] readAll(String p) throws Exception {
        try (InputStream in = new FileInputStream(p); ByteArrayOutputStream bo = new ByteArrayOutputStream()) {
            byte[] b = new byte[8192]; int n;
            while ((n = in.read(b)) > 0) bo.write(b, 0, n);
            return bo.toByteArray();
        }
    }
    static String hex(byte[] b, int off, int len) {
        StringBuilder s = new StringBuilder();
        for (int i = 0; i < len && off + i < b.length; i++) s.append(String.format("%02x", b[off+i]));
        return s.toString();
    }
    public static void main(String[] args) throws Exception {
        System.load(args[0]);
        System.out.println("ver=" + PorcupineNative.getVersion() + " rate=" + PorcupineNative.getSampleRate() + " frame=" + PorcupineNative.getFrameLength());
        String key = "s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA==";
        long h = 0;
        try {
            h = PorcupineNative.init(key, args[1], new String[]{args[2]}, new float[]{0.5f});
            System.out.println("INIT_OK handle=" + h);
        } catch (Throwable t) {
            System.out.println("INIT_ERR " + t);
            return;
        }
        if (args.length > 3 && !args[3].equals("-")) {
            byte[] wb = readAll(args[3]);
            int start = 0;
            if (wb.length > 12 && wb[0]=='R' && wb[1]=='I' && wb[2]=='F' && wb[3]=='F') {
                // find "data" chunk
                for (int i = 12; i + 8 <= wb.length; ) {
                    String id = new String(wb, i, 4, "ISO-8859-1");
                    int sz = (wb[i+4]&0xff) | ((wb[i+5]&0xff)<<8) | ((wb[i+6]&0xff)<<16) | ((wb[i+7]&0xff)<<24);
                    if (id.equals("data")) { start = i + 8; System.out.println("wav data start=" + start + " bytes=" + sz); break; }
                    i += 8 + sz + (sz & 1);
                }
            }
            int frame = PorcupineNative.getFrameLength();
            short[] buf = new short[frame];
            int hits = 0;
            for (int pos = start; pos + frame * 2 <= wb.length; pos += frame * 2) {
                for (int i = 0; i < frame; i++) buf[i] = (short)((wb[pos + 2*i] & 0xff) | (wb[pos + 2*i + 1] << 8));
                int idx = PorcupineNative.process(h, buf);
                if (idx >= 0) { hits++; System.out.println("HIT idx=" + idx + " t=" + ((pos - start) / 2.0 / 16000.0) + "s"); }
            }
            System.out.println("hits=" + hits);
        } else {
            short[] buf = new short[PorcupineNative.getFrameLength()];
            int r = PorcupineNative.process(h, buf);
            System.out.println("silence process=" + r);
        }
        PorcupineNative.delete(h);
        System.out.println("DONE");
    }
}
