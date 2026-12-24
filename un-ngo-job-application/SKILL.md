---
name: un-ngo-job-application
description: Prepare a job application for the UN, an international organization or an NGO - compare a vacancy with a CV, then write a tailored CV and cover letter as polished Word files, in English or French, and prepare for a competency-based interview.
---

# UN and NGO job application

## Golden rules
- **Never invent anything**: no figure, tool, date, title, degree or result. Write a missing fact as a placeholder, such as `[number of users]`. The Word file shows it in yellow.
- **The application stays the candidate's own.** Ask them to read and correct every line. Check what the vacancy and the organization say about AI, and tell the candidate about any limit or duty to disclose. Do not help with answers during a live test or interview.
- **Never submit** an application or send an e-mail. Leave legal statements, medical questions and declarations to the candidate.
- Keep personal data out of the files unless the vacancy asks for it: no photo, age, marital status or ID number.

## 1. Read the vacancy
Ask for the link or full text. If the page does not open, ask for the text. Do not work from a guessed vacancy.

Note the exact title, number, grade, contract type, duty station, closing date and time zone, language, and any nationality limit. National posts (such as NO and G grades) are normally for nationals of the country, so check eligibility first.

Then list:
- **minimum requirements**: degree, years of experience in the exact field, languages
- **desirable requirements**
- **main duties** and technical keywords, in the vacancy's own words
- **values and competencies** that will be assessed

## 2. Collect the facts
Ask for the current CV and any project notes. Point out problems before you write: overlapping dates, gaps, unfinished degrees shown as complete, or years of experience that the dates do not support.

## 3. Compare, then give an honest verdict
Show a table: requirement | evidence in the CV | proven, partial or missing. Put minimum requirements first.

- **Apply**: every minimum requirement is proven.
- **Apply with care**: a minimum requirement is only partly proven. Say which one and how to prove it.
- **Do not apply**: a minimum requirement is missing. Say so, and suggest a better grade or type of post.

Never promise a shortlist or a result with screening software. Wait for the candidate's decision before you write the documents.

## 4. Write the CV
Use the language of the vacancy.

- **Summary**: 3 to 5 lines. Give the years of experience in the exact field and the strongest matches.
- **Competencies**: 2 to 4 groups, using the vacancy's words when they are true.
- **Achievements**: 3 to 6 bullets with a result.
- **Experience**: newest first, 3 to 6 bullets for recent posts, 1 to 3 for older ones. Give month and year.
- **Bullets**: start with a verb, then say what was done, for whom, and what changed. One idea each, two lines at most. Avoid "responsible for".
- Prove each minimum requirement at least once. Spell out an acronym the first time.
- Aim for 2 pages, or 3 for a senior profile, unless the vacancy sets another limit.

## 5. Write the cover letter
One page, 4 or 5 paragraphs: why this post, two short stories that answer its main duties, what the candidate brings, and a simple ending. Give the exact title and vacancy number in the subject line. Do not repeat the CV or praise the organization in general terms.

## 6. Build the Word files
Do not format the documents by hand. Write one JSON file with the same fields as [`assets/example-en.json`](assets/example-en.json) or [`assets/example-fr.json`](assets/example-fr.json), then run:

```bash
pip install python-docx
python scripts/build_word.py application.json output
```

The script sets the page, fonts, spacing, bullets, dates and French spaces. In the JSON:
- `lang` is `en` or `fr`; `paper` is `A4` or `Letter`; `cv_pages` is the page limit.
- Write plain text only: no Markdown, bullets, tabs or line breaks.
- Leave out any section that is empty.

## 7. Check every page before delivery
1. Read the script's report. Fix every problem except placeholders, which only the candidate can fill in.
2. Convert both files to PDF, turn each page into an image and look at it:
   ```bash
   soffice --headless --convert-to pdf file.docx
   pdftoppm -r 80 -png file.pdf page
   ```
3. Look for a job title alone at the bottom of a page, a last page with only a few lines, a bullet longer than two lines, or a date out of line.
4. If a document is too long, **cut words**. Never shrink the text or the margins.
5. Compare the CV with the source facts, line by line.

If these tools are missing, say that the layout was not checked and ask the candidate to open the files in Word.

Give the two `.docx` files with the closing date, the placeholders to complete and the main gaps.

## 8. Fill in the online form
Many UN systems rely on the online form, not the attached CV, so the form needs the same care. Give the text for each job as plain text and count the characters against the limit of each field. Yes/no screening questions can exclude a candidate: answer them only from proven facts.

## 9. Prepare the interview
Read [`references/interview.md`](references/interview.md). Use the framework named in the vacancy, prepare one real story for each competency, then run a practice interview with one question at a time.
