package ai.picovoice.porcupine;

import java.io.*;
import java.util.*;

public class ScanAndroid {
    public static void main(String[] args) throws Exception {
        System.load(args[0]);
        String key = "s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA==";
        File dir = new File(args[2]);
        File[] fs = dir.listFiles((d, n) -> n.endsWith(".ppn"));
        Arrays.sort(fs, Comparator.comparing(File::getName));
        System.out.println("VERSION " + PorcupineNative.getVersion() + " COUNT " + fs.length);
        for (File f : fs) {
            try {
                long h = PorcupineNative.init(key, args[1], "", new String[]{f.getPath()}, new float[]{0.5f});
                System.out.println("OK " + f.getName());
                PorcupineNative.delete(h);
            } catch (Throwable t) {
                String m = String.valueOf(t.getMessage()).replace('\n', ' ');
                if (m.length() > 160) m = m.substring(0, 160);
                System.out.println("ERR " + f.getName() + " " + m);
            }
        }
        System.out.println("DONE");
    }
}
