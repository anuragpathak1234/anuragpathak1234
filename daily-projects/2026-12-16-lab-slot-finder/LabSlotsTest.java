import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

public class LabSlotsTest {
    static List<LabSlots.Slot> slots(String... lines) {
        return LabSlots.readBusy(List.of(lines));
    }

    static void check(String name, boolean ok) {
        if (!ok) throw new AssertionError(name);
        System.out.println("PASS " + name);
    }

    static void expectInvalid(String name, Runnable task) {
        try {
            task.run();
        } catch (IllegalArgumentException expected) {
            check(name, true);
            return;
        }
        throw new AssertionError(name);
    }

    // Independent check: mark every occupied minute and try every start time.
    static void checkRandomDays() {
        Random random = new Random(16);
        LocalTime nine = LocalTime.of(9, 0);
        for (int day = 0; day < 200; day++) {
            boolean[] occupied = new boolean[480];
            List<LabSlots.Slot> busy = new ArrayList<>();
            int count = random.nextInt(15);
            for (int i = 0; i < count; i++) {
                int start = random.nextInt(600) - 60;
                int end = start + 1 + random.nextInt(120);
                busy.add(new LabSlots.Slot(nine.plusMinutes(start), nine.plusMinutes(end)));
                for (int m = Math.max(0, start); m < Math.min(480, end); m++) {
                    occupied[m] = true;
                }
            }
            int needed = 1 + random.nextInt(120);
            List<LabSlots.Slot> windows = LabSlots.findWindows(busy, needed);
            for (int start = 0; start + needed <= 480; start++) {
                boolean possible = true;
                for (int m = start; m < start + needed; m++) {
                    if (occupied[m]) possible = false;
                }
                LocalTime from = nine.plusMinutes(start);
                LocalTime to = from.plusMinutes(needed);
                boolean found = windows.stream().anyMatch(w ->
                    !from.isBefore(w.start()) && !to.isAfter(w.end()));
                if (possible != found) {
                    throw new AssertionError("Day " + day + " at " + from);
                }
            }
        }
        check("all possible starts across 200 synthetic days", true);
    }

    public static void main(String[] args) throws IOException {
        var sample = LabSlots.readBusy(Files.readAllLines(Path.of("busy.txt")));
        check("sample and exact fit", LabSlots.findWindows(sample, 60)
            .equals(slots("11:45 12:45", "14:00 15:45")));
        check("longer meeting", LabSlots.findWindows(sample, 90)
            .equals(slots("14:00 15:45")));
        check("empty calendar", LabSlots.findWindows(slots(), 480)
            .equals(slots("09:00 17:00")));
        check("full calendar", LabSlots.findWindows(slots("08:00 18:00"), 1).isEmpty());
        check("outside lab hours", LabSlots.findWindows(slots("17:00 18:00", "07:00 09:00"), 1)
            .equals(slots("09:00 17:00")));
        check("nested, duplicate and touching bookings", LabSlots.findWindows(
            slots("11:00 12:00", "09:00 11:00", "09:15 09:30", "11:00 12:00"), 1)
            .equals(slots("12:00 17:00")));
        check("too long", LabSlots.findWindows(slots(), 481).isEmpty());
        expectInvalid("zero duration", () -> LabSlots.findWindows(slots(), 0));
        expectInvalid("invalid clock", () -> slots("10:60 12:00"));
        expectInvalid("missing end", () -> slots("11:15"));
        expectInvalid("overnight booking", () -> slots("22:00 01:00"));
        checkRandomDays();
    }
}
