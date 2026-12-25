package practice.designpattern;

// Structural: chuyển giao diện cũ sang giao diện client mong đợi.
interface MediaPlayer {
    void play(String file);
}

class LegacyMp3Player {
    void playMp3(String file) { System.out.println("Phát mp3: " + file); }
}

class Mp3Adapter implements MediaPlayer {
    private final LegacyMp3Player legacy = new LegacyMp3Player();

    public void play(String file) { legacy.playMp3(file); }
}

public class P06_Adapter {
    public static void main(String[] args) {
        MediaPlayer p = new Mp3Adapter();
        p.play("bai-hat.mp3");
    }
}
