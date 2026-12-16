# Lab Slot Finder

**When can the whole team use the lab?** Put each teammate’s classes and the room’s existing bookings in a single file. This Java program finds shared free windows and recommends the earliest meeting that fits.

## Run it

Use JDK 21 in this folder. No packages or network access are needed.

```sh
java LabSlots.java busy.txt 60
```

The [sample timetable](busy.txt) is fictional. With a 60-minute meeting, the output is

```text
Lab hours 09:00-17:00 | Need 60 minutes
11:45-12:45  (60 minutes free)
14:00-15:45  (105 minutes free)
Earliest meeting 11:45-12:45
```

Try `java LabSlots.java busy.txt 90`. The first gap is too short, so the earliest meeting moves to 14:00–15:30.

## Use a different timetable

Each line contains a start time, an end time and an optional description, like `10:15 11:15 Database lecture`. Use 24-hour HH:mm times. Blank lines and lines starting with `#` are ignored. A booking ending at 11:45 leaves 11:45 available for the next meeting.

[LabSlots.java](LabSlots.java) sorts bookings by start time. A cursor tracks the furthest end reached so far, starting at opening time. Before each booking, the program checks whether the gap from the cursor is long enough. A short booking inside a longer one cannot move the cursor backward. After the last booking it also checks the gap until closing time.

For *n* bookings, sorting takes O(n log n) time and the scan takes O(n) time. The program uses O(n) extra space.

## Test it

```sh
javac LabSlots.java LabSlotsTest.java
java LabSlotsTest
```

[Tests](LabSlotsTest.java) cover exact fits, overlapping bookings, a fully booked lab and invalid times. A second approach marks occupied minutes on 200 synthetic days and checks every possible meeting start against the sorted scan.

**Limits.** One room, one day, 09:00–17:00, whole minutes and no travel buffer. Everyone must be free. The program only suggests times.

**10-minute exercise.** Print the latest possible start for each window using `slot.end().minusMinutes(needed)`. For the 60-minute example, the second window should allow a start as late as 14:45.

Developed with AI assistance from ChatGPT using synthetic data.
