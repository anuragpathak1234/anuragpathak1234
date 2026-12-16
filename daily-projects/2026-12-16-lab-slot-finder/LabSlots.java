import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.LocalTime;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

public class LabSlots {
    static final LocalTime OPEN = LocalTime.of(9, 0);
    static final LocalTime CLOSE = LocalTime.of(17, 0);

    record Slot(LocalTime start, LocalTime end) {
        Slot {
            if (!start.isBefore(end)) {
                throw new IllegalArgumentException("End must be later than start");
            }
        }

        long minutes() {
            return Duration.between(start, end).toMinutes();
        }
    }

    static List<Slot> readBusy(List<String> lines) {
        List<Slot> busy = new ArrayList<>();
        int number = 0;
        for (String line : lines) {
            number++;
            line = line.strip();
            if (line.isEmpty() || line.startsWith("#")) continue;

            String[] fields = line.split("\\s+", 3);
            try {
                if (fields.length < 2 || fields[0].length() != 5 || fields[1].length() != 5) {
                    throw new IllegalArgumentException();
                }
                busy.add(new Slot(LocalTime.parse(fields[0]), LocalTime.parse(fields[1])));
            } catch (DateTimeParseException | IllegalArgumentException e) {
                throw new IllegalArgumentException(
                    "Line " + number + " needs two increasing times in HH:mm format");
            }
        }
        return busy;
    }

    // A booking by any team member or the room blocks the whole team.
    static List<Slot> findWindows(List<Slot> busy, int needed) {
        if (needed <= 0) throw new IllegalArgumentException("Minutes must be positive");
        List<Slot> sorted = new ArrayList<>(busy);
        sorted.sort(Comparator.comparing(Slot::start));

        List<Slot> free = new ArrayList<>();
        LocalTime cursor = OPEN;
        for (Slot block : sorted) {
            if (!block.start().isBefore(CLOSE)) break;
            if (Duration.between(cursor, block.start()).toMinutes() >= needed) {
                free.add(new Slot(cursor, block.start()));
            }
            // A shorter booking inside a longer one must never move us backward.
            if (block.end().isAfter(cursor)) cursor = block.end();
        }
        if (Duration.between(cursor, CLOSE).toMinutes() >= needed) {
            free.add(new Slot(cursor, CLOSE));
        }
        return free;
    }

    public static void main(String[] args) {
        if (args.length > 2) {
            System.err.println("Usage: java LabSlots [busy.txt] [minutes]");
            System.exit(2);
        }
        try {
            Path file = Path.of(args.length > 0 ? args[0] : "busy.txt");
            int needed = args.length > 1 ? Integer.parseInt(args[1]) : 60;
            List<Slot> windows = findWindows(readBusy(Files.readAllLines(file)), needed);
            System.out.printf("Lab hours %s-%s | Need %d minutes%n", OPEN, CLOSE, needed);
            if (windows.isEmpty()) {
                System.out.println("No shared window fits.");
                return;
            }
            for (Slot slot : windows) {
                System.out.printf("%s-%s  (%d minutes free)%n",
                    slot.start(), slot.end(), slot.minutes());
            }
            LocalTime first = windows.get(0).start();
            System.out.printf("Earliest meeting %s-%s%n", first, first.plusMinutes(needed));
        } catch (NumberFormatException e) {
            System.err.println("Enter minutes as a whole number.");
            System.exit(2);
        } catch (IOException | IllegalArgumentException e) {
            System.err.println("Cannot plan meeting. " + e.getMessage());
            System.exit(2);
        }
    }
}
