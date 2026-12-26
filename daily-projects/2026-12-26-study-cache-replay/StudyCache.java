import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.Objects;

/** Replay study page requests against two equally sized, initially empty caches. */
public class StudyCache {
    enum Policy { FIFO, LRU }

    record Visit(boolean hit, String evicted) {
        String describe() {
            if (hit) return "hit";
            return evicted == null ? "load" : "load, drop " + evicted;
        }
    }

    static class Cache {
        private final int capacity;
        private final LinkedHashMap<String, Boolean> pages;
        private int loads;

        Cache(int capacity, Policy policy) {
            if (capacity < 1) throw new IllegalArgumentException("Capacity must be positive");
            Objects.requireNonNull(policy, "A policy is required");
            this.capacity = capacity;
            // FIFO keeps insertion order. LRU moves a page to the end on each hit.
            pages = new LinkedHashMap<>(16, 0.75f, policy == Policy.LRU);
        }

        Visit visit(String page) {
            if (page == null || page.isBlank()) {
                throw new IllegalArgumentException("Page IDs cannot be blank");
            }
            // get refreshes access order in LRU mode. containsKey would skip that step.
            if (pages.get(page) != null) return new Visit(true, null);

            loads++;
            String evicted = null;
            if (pages.size() == capacity) {
                evicted = pages.pollFirstEntry().getKey();
            }
            pages.put(page, true);
            return new Visit(false, evicted);
        }

        int loads() {
            return loads;
        }
    }

    static void replay(int capacity, String[] requests) {
        Cache fifo = new Cache(capacity, Policy.FIFO);
        Cache lru = new Cache(capacity, Policy.LRU);
        int width = "Page".length();
        for (String page : requests) {
            if (page.isBlank()) throw new IllegalArgumentException("Page IDs cannot be blank");
            width = Math.max(width, page.length());
        }
        String row = "%-" + width + "s  %-" + (width + 11) + "s  %s%n";
        System.out.printf("%d requests | %d cache slots%n", requests.length, capacity);
        System.out.printf(row, "Page", "FIFO", "LRU");
        for (String page : requests) {
            System.out.printf(row, page, fifo.visit(page).describe(), lru.visit(page).describe());
        }
        System.out.printf("Page loads | FIFO %d | LRU %d%n", fifo.loads(), lru.loads());
    }

    public static void main(String[] args) {
        if (args.length == 0) {
            replay(2, new String[]{"graphs", "stacks", "graphs", "trees", "graphs"});
            return;
        }
        if (args.length < 2) {
            System.err.println("Usage: java StudyCache <capacity> <page> [more pages...]");
            System.exit(2);
        }
        try {
            replay(Integer.parseInt(args[0]), Arrays.copyOfRange(args, 1, args.length));
        } catch (NumberFormatException e) {
            System.err.println("Use a whole number for capacity.");
            System.exit(2);
        } catch (IllegalArgumentException e) {
            System.err.println(e.getMessage());
            System.exit(2);
        }
    }
}
