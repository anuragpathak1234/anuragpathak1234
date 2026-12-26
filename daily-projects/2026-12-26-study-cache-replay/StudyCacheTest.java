import java.util.HashMap;
import java.util.Map;
import java.util.Objects;
import java.util.Random;

public class StudyCacheTest {
    static void check(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    static void expectInvalid(Runnable task) {
        try {
            task.run();
        } catch (IllegalArgumentException expected) {
            return;
        }
        throw new AssertionError("Expected invalid input to be rejected");
    }

    static void checkSequence(String lastPage, int fifoLoads, int lruLoads) {
        var fifo = new StudyCache.Cache(2, StudyCache.Policy.FIFO);
        var lru = new StudyCache.Cache(2, StudyCache.Policy.LRU);
        for (String page : new String[]{"graphs", "stacks", "graphs"}) {
            fifo.visit(page);
            lru.visit(page);
        }
        check("graphs".equals(fifo.visit("trees").evicted()), "FIFO must drop graphs");
        check("stacks".equals(lru.visit("trees").evicted()), "LRU must drop stacks");
        fifo.visit(lastPage);
        lru.visit(lastPage);
        check(fifo.loads() == fifoLoads && lru.loads() == lruLoads, "Wrong load counts");
    }

    // Independent reference: scan timestamps to find the oldest eligible page.
    static void compareWithTimestamps(StudyCache.Policy policy, int capacity, String[] pages) {
        var cache = new StudyCache.Cache(capacity, policy);
        Map<String, Integer> timestamps = new HashMap<>();
        int loads = 0;
        for (int time = 0; time < pages.length; time++) {
            String page = pages[time];
            boolean hit = timestamps.containsKey(page);
            String dropped = null;
            if (!hit) {
                loads++;
                if (timestamps.size() == capacity) {
                    for (String key : timestamps.keySet()) {
                        if (dropped == null || timestamps.get(key) < timestamps.get(dropped)) {
                            dropped = key;
                        }
                    }
                    timestamps.remove(dropped);
                }
            }
            if (!hit || policy == StudyCache.Policy.LRU) timestamps.put(page, time);

            var result = cache.visit(page);
            check(result.hit() == hit && Objects.equals(result.evicted(), dropped)
                    && cache.loads() == loads, policy + " mismatch at request " + time);
        }
    }

    public static void main(String[] args) {
        checkSequence("graphs", 4, 3);
        checkSequence("stacks", 3, 4);
        expectInvalid(() -> new StudyCache.Cache(0, StudyCache.Policy.LRU));
        expectInvalid(() -> new StudyCache.Cache(-1, StudyCache.Policy.FIFO));
        for (var policy : StudyCache.Policy.values()) {
            var single = new StudyCache.Cache(1, policy);
            expectInvalid(() -> single.visit("  "));
            check(!single.visit("trees").hit(), "First visit must load");
            check(single.visit("trees").hit(), "Repeated visit must hit");
            check("trees".equals(single.visit("graphs").evicted()), "One-slot eviction");
            check(single.loads() == 2, "Invalid requests and hits should cost no loads");
        }
        System.out.println("Passed both example sequences and edge cases.");

        Random random = new Random(26);
        String[] topics = {"arrays", "trees", "lists", "graphs"};
        int comparisons = 0;
        for (int trial = 0; trial < 100; trial++) {
            String[] pages = new String[25];
            for (int i = 0; i < pages.length; i++) {
                pages[i] = topics[random.nextInt(topics.length)];
            }
            for (int capacity = 1; capacity <= topics.length; capacity++) {
                for (var policy : StudyCache.Policy.values()) {
                    compareWithTimestamps(policy, capacity, pages);
                    comparisons += pages.length;
                }
            }
        }
        System.out.println("Passed " + comparisons + " request checks against timestamps.");
    }
}
