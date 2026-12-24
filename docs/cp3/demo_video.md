# CP3: Demo video plan (5 minutes)

The course sets the first four parts and their times. It names nothing for 4:30–5:00, so that is our closing and spare time.

| Time | Part | On screen | Speaker |
|---|---|---|---|
| 0:00–0:30 | The problem and who has it | Title, then one simple picture | TODO |
| 0:30–2:00 | Live demo, two people at once | Two LabKnow windows side by side | Two members: "Dana" and "Chris" |
| 2:00–3:30 | Evidence | The before/after table, then the limits | TODO |
| 3:30–4:30 | What we would do differently | Three short lines | TODO (all four, if possible) |
| 4:30–5:00 | Closing | Repository link, names | TODO |

At a calm pace, 30 seconds is about 65–70 words.

## Part 1. The problem (0:00–0:30)

> "In a shared wet lab, one person's experiment is often the next person's starting point. But the details that matter, such as what they changed and why, are often missing from the shared files. So a master's student searches Drive, the lab storage and Benchling, finds half an answer, and still has to message the person who ran it. LabKnow is for those two people: the one who knows, and the one who has to ask."

## Part 2. Live demo (0:30–2:00)

Two members, each on their own window, both visible all the time. We ran these steps twice on `cp3-demo` with the real model on Dec 23 (through the API), and got the same answers both times.

| Time | Chris Wu (left) | Dana Huang (right) | Say |
|---|---|---|---|
| 0:30 | Asks `How do I make a glycerol stock?` | On **Add a record**, title and text already pasted | "Chris needs a method that Dana has used. He asks LabKnow." |
| 0:40 | Sees **Not enough in the records** | | "Nobody has recorded it, so LabKnow says so. It doesn't make up an answer." |
| 0:50 | Leaves this screen open | Sends the record; the first question appears | "Dana adds her notes at the same time. LabKnow asks about what is missing." |
| 1:00 | | Skips the two questions | "She can skip what she doesn't know. It stays visible as a gap." |
| 1:10 | | **Check the draft**: points at the amounts, the result and the gap | "The model wrote this draft. Dana checks it against her own text." |
| 1:25 | | **Confirm record**, then **Confirm and publish** | "Nothing can be searched until she confirms it." |
| 1:35 | Asks the same question again | Stays visible | "Chris asks again." |
| 1:40 | Sees the answer, Dana's name and the source; opens the source | | "Now he gets the amounts, the source, and Dana's name. The missing detail is shown too." |
| 1:55 | | | "Dana wrote it once. The next person can find it as well." |

**Dana's record.** Title: `Glycerol stock of strain X`. Text:

```text
Mixed 500 µL overnight culture of strain X with 500 µL 50% glycerol, froze at -80 C. Revived fine after 2 weeks.
```

**Expected answer** (the wording can differ a little): *"Dana Huang prepared a glycerol stock by mixing 500 µL overnight culture with 500 µL 50% glycerol and freezing at -80 C. The resulting stock revived fine after 2 weeks."*

**Don't ask** how long the stock lasts. In our rehearsal the model answered that it "lasted 2 weeks", but the record only says it revived fine after 2 weeks.

## Part 3. Evidence (2:00–3:30)

Show this table and keep it on screen:

| | Before | With LabKnow |
|---|---|---|
| Still had to ask the labmate | 2 of 2 | 0 of 2 |
| Search | About 3 and 5 minutes, without a full answer | Under 15 seconds per question |
| Labmate's effort | Answers each person | About 2 minutes for 3 records, once |

> "On December 22 we tested the version you just saw with three researchers from outside our team, on their own real experiments. Two of them needed details about the third one's work.
>
> First they used their normal tools. They spent about three and five minutes, and found an entry in Benchling without enough detail. Both still needed to ask.
>
> Then the third researcher logged three records in LabKnow, in about two minutes. Both people asked the same three questions. Each answer came in under fifteen seconds, the researcher checked that they were correct, and neither person needed to ask."

Then show the limits:

> "This is a small test: two people searching, in one lab. We chose the questions, and we knew the records had the answers. So it shows that LabKnow can stop a repeated question once the knowledge is recorded. It doesn't show that people will keep recording it.
>
> It also showed us a mistake. Two of the three asked for file upload, which LabKnow already has. They hadn't noticed it."

If there is time, add one line: *"Our prompt tests pass 13 of 18 cases on this version. The failures are listed in the report."*

## Part 4. What we would do differently (3:30–4:30)

> TODO (everyone): use the same three points as the report, §4.3. About 20 seconds each: what happened, then what we would do instead.

## Part 5. Closing (4:30–5:00)

> "LabKnow doesn't replace asking your labmates. It means they only have to explain it once. Thank you."

Show the repository link and all four names. Stop before 5:00.

## Setting up

1. Check out `cp3-demo` in a clean folder and follow the README with the real model (`/api/health` must say `llama_server`).
2. Start from an empty database: stop the server, delete `data/app.sqlite3`, run the seed command. **Do not use the database from the Dec 22 study: it has real lab data.** Reset again before every take.
3. Get two windows on screen, in one of these ways:
   - **Two laptops:** start the server with `--host 0.0.0.0`. The second person opens `http://<first laptop's IP>:8000`. Share both screens in one call and record it, or record both and put them side by side.
   - **One laptop, two people:** one normal window and one private window side by side, each person controlling one. Show both people on camera, or say who is who, so it does not look like one person clicking.
4. Choose Chris Wu in one window and Dana Huang in the other. Zoom both to about 125%.
5. Close notifications, `.env`, terminals and any tab with lab data.

## Before submitting

- [ ] Two people are clearly using it at the same time.
- [ ] Only made-up data is visible. No key, server address or participant name.
- [ ] Under 5:00, and each part starts close to its set time.
- [ ] The voice is clear, and the text is readable on a laptop at normal size.
- [ ] The numbers match the report.
- [ ] The file is `Group17_DemoVideo.mp4`. If the zip is too big for E3, use a link and open it in a private window to check that anyone can view it.
