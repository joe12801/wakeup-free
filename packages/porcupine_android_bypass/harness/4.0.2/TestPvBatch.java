package ai.picovoice.porcupine;

import java.io.*;
import java.util.*;

public class TestPvBatch {
    static byte[] readAll(String p) throws Exception {
        try (InputStream in = new FileInputStream(p); ByteArrayOutputStream bo = new ByteArrayOutputStream()) {
            byte[] b = new byte[8192]; int n;
            while ((n = in.read(b)) > 0) bo.write(b, 0, n);
            return bo.toByteArray();
        }
    }
    static int wavStart(byte[] wb) {
        if (wb.length > 12 && wb[0]=='R' && wb[1]=='I' && wb[2]=='F' && wb[3]=='F') {
            for (int i = 12; i + 8 <= wb.length; ) {
                String id = new String(wb, i, 4, java.nio.charset.StandardCharsets.ISO_8859_1);
                int sz = (wb[i+4]&0xff) | ((wb[i+5]&0xff)<<8) | ((wb[i+6]&0xff)<<16) | ((wb[i+7]&0xff)<<24);
                if (id.equals("data")) return i + 8;
                i += 8 + sz + (sz & 1);
            }
        }
        return 0;
    }
    public static void main(String[] args) throws Exception {
        System.load(args[0]);
        String key = "s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA==";
        float sens = args.length > 4 ? Float.parseFloat(args[4]) : 0.5f;
        long h;
        try {
            h = PorcupineNative.init(key, args[1], "", new String[]{args[2]}, new float[]{sens});
        } catch (Throwable t) {
            System.out.println("INIT_ERR " + t);
            return;
        }
        System.out.println("INIT_OK " + PorcupineNative.getVersion());
        File dir = new File(args[3]);
        File[] fs = dir.listFiles((d, n) -> n.endsWith(".wav"));
        Arrays.sort(fs, Comparator.comparing(File::getName));
        int frame = PorcupineNative.getFrameLength();
        short[] buf = new short[frame];
        for (File f : fs) {
            byte[] wb = readAll(f.getPath());
            int start = wavStart(wb);
            int hits = 0;
            StringBuilder ts = new StringBuilder();
            for (int pos = start; pos + frame * 2 <= wb.length; pos += frame * 2) {
                for (int i = 0; i < frame; i++) buf[i] = (short)((wb[pos + 2*i] & 0xff) | (wb[pos + 2*i + 1] << 8));
                int idx = PorcupineNative.process(h, buf);
                if (idx >= 0) { hits++; if (ts.length() < 60) ts.append(String.format("%.2f,", (pos - start) / 2.0 / 16000.0)); }
            }
            System.out.println("WAV " + f.getName() + " HITS " + hits + " " + ts);
        }
        PorcupineNative.delete(h);
        System.out.println("DONE");
    }
}
