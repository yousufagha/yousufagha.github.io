---
title: Finding Arabic lyrics that were filed under English letters
description: How a consonant-only comparison fixed a lyrics miss in Alfaaz, and how an eval kept it from causing wrong matches.
date: 2026-12-10
tags: [evals, matching, arabic, open-source]
draft: false
---

Alfaaz is an open-source Android app that shows time-synced lyrics for whatever is playing, on the phone and on Android Auto. It gets lyrics from LRCLIB, a public lyrics database. I contribute to it alongside its maintainer, Zain.

## The miss

The app already had an evaluation: 30 songs as music players report them, each labelled with the right answer, and a replay of LRCLIB's real replies so every run gives the same result. It found the right synced lyrics for 26 of 28 songs. Both misses were titles in Arabic script.

One of them was Amr Diab's "تملي معاك". LRCLIB had the song, with synced lyrics, under the title "Tamally maak". The app searched, got it back, and threw it away, because its check asked whether the found title contained the searched one. Across two scripts that can never be true.

## What didn't work

The obvious shortcut was to accept a result if the artist matched and the song length was within three seconds. Looking at the real search results ruled it out. A search for one Amr Diab song returned five of his songs, and a seven-second window is wide enough to catch the wrong one.

## What did

Arabic script usually leaves short vowels unwritten, so the consonants are the part both spellings share. I wrote a function that reduces a title to its consonant skeleton:

- drop vowels, the weak letters alif, waw and ya, hamza and ain;
- map close sounds in Arabic, Urdu and Latin to one letter, so ق, ك and q all become k;
- treat the h in kh, sh and th as part of the consonant before it;
- collapse repeats.

"تملي معاك" and "Tamally maak" both become `tmlmk`, and "عمرو دياب" and "Amr Diab" both become `mrdb`.

A cross-script match then has to pass three checks: the same title skeleton, the same artist (by spelling or by skeleton), and a length within three seconds. Skeletons shorter than three letters never count, because "آه يا ليل" and "Ah Ya Leil" come down to two letters, which far too many titles share. Within one script nothing changed: "Song" and "Sing" have the same skeleton but still don't match.

## Results

| Lyrics eval, original 28 songs | Before | After |
|---|---|---|
| Right synced lyrics | 26 (92%) | 27 (96%) |
| Songs that should find nothing and did | 2 of 2 | 2 of 2 |
| Other outcomes changed | | none |

I wrote the tests first and watched each one fail before writing the code. The change ships with six of them, covering the match and each way it should be refused.

## What it doesn't fix

I added a second Arabic song, "صعبان عليا", to the eval, and it is still a miss. LRCLIB's search returns nothing for the Arabic title, so there is no result to compare. Searches in Urdu script return nothing at all. Both need a search in Latin letters first, which is a separate change. I left the case in the eval so that change can be measured.

The code is in [pull request #54](https://github.com/MZainKh/alfaaz/pull/54).
