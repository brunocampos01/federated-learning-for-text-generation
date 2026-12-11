"""Preprocesses the Shakespeare dataset for federated training.

Copyright 2017 Google Inc.
Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at
    https://www.apache.org/licenses/LICENSE-2.0
Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.

To run:
  python src/preprocess_shakespeare.py data/raw/100.txt data/federation

The raw data is the 1994 Project Gutenberg edition (file 100.txt inside
1994-01-100.zip). The line numbers below (END_OF_PLAYS_LINE) only match that
edition; see src/download_dataset.sh.

Note that The Comedy of Errors has an incorrect indentation compared to all the
other plays in the file. The code below reflects that issue.

Authors: loeki@google.com, mcmahan@google.com
Disclaimer: This is not an official Google product.
"""
import collections
import json
import os
import re
import sys

# Line (in the raw file, header excluded) after which the plays end.
END_OF_PLAYS_LINE = 124195
# The title is 2 to 7 lines above "by William Shakespeare".
TITLE_OFFSETS = range(2, 8)
USERS_DIR_NAME = 'users_split_by_persons'

# Regular expression to capture an actor's name, and line continuation
CHARACTER_RE = re.compile(r'^  ([a-zA-Z][a-zA-Z ]*)\. (.*)')
CONT_RE = re.compile(r'^    (.*)')
# The Comedy of Errors has errors in its indentation so we need to use
# different regular expressions.
COE_CHARACTER_RE = re.compile(r'^([a-zA-Z][a-zA-Z ]*)\. (.*)')
COE_CONT_RE = re.compile(r'^(.*)')


def _match_character_regex(line, comedy_of_errors=False):
    return (COE_CHARACTER_RE.match(line) if comedy_of_errors
            else CHARACTER_RE.match(line))


def _match_continuation_regex(line, comedy_of_errors=False):
    return (
        COE_CONT_RE.match(line) if comedy_of_errors else CONT_RE.match(line))


def _find_title(slines, i):
    for offset in TITLE_OFFSETS:
        if slines[i - offset].strip():
            return slines[i - offset].strip()
    return ''


def _split_into_plays(shakespeare_full):
    """Splits the full data by play."""
    # List of tuples (play_name, dict from character to list of lines)
    plays = []
    discarded_lines = []  # Track discarded lines.
    slines = shakespeare_full.splitlines(True)[1:]

    # skip contents, the sonnets, and all's well that ends well
    author_count = 0
    start_i = 0
    for i, l in enumerate(slines):
        if 'by William Shakespeare' in l:
            author_count += 1
        if author_count == 2:
            start_i = i - 5
            break
    slines = slines[start_i:]

    current_character = None
    characters = collections.defaultdict(list)
    comedy_of_errors = False
    for i, line in enumerate(slines):
        # This marks the end of the plays in the file.
        if i > END_OF_PLAYS_LINE - start_i:
            break
        # This is a pretty good heuristic for detecting the start of a new play:
        if 'by William Shakespeare' in line:
            current_character = None
            characters = collections.defaultdict(list)
            title = _find_title(slines, i)
            assert title, (
                'Parsing error on line %d. Expecting title 2 to 7 lines above.' %
                i)
            comedy_of_errors = (title == 'THE COMEDY OF ERRORS')
            # Degenerate plays are removed at the end of the method.
            plays.append((title, characters))
            continue
        match = _match_character_regex(line, comedy_of_errors)
        if match:
            character, snippet = match.group(1), match.group(2)
            # Some character names are written with multiple casings, e.g., SIR_Toby
            # and SIR_TOBY. To normalize the character names, we uppercase each name.
            character = character.upper()
            if not (comedy_of_errors and character.startswith('ACT ')):
                characters[character].append(snippet)
                current_character = character
            else:
                current_character = None
            continue
        elif current_character:
            match = _match_continuation_regex(line, comedy_of_errors)
            if match:
                if comedy_of_errors and match.group(1).startswith('<'):
                    current_character = None
                else:
                    characters[current_character].append(match.group(1))
                continue
        # Didn't consume the line. The sonnets were already skipped above,
        # so every remaining unconsumed line is tracked.
        line = line.strip()
        if line:
            discarded_lines.append('%d:%s' % (i + start_i, line))
    # Remove degenerate "plays".
    return [play for play in plays if len(play[1]) > 1], discarded_lines


def _remove_nonalphanumerics(filename):
    return re.sub('\\W+', '_', filename)


def play_and_character(play, character):
    return _remove_nonalphanumerics((play + '_' + character).replace(' ', '_'))


def _get_train_test_by_character(plays, test_fraction=0.2):
    """Splits character data into train and test sets.

    The split is ordered: the last `test_fraction` of each character's lines
    are the test set. If test_fraction <= 0, all_test_examples is empty.

    plays := list of (play, dict) tuples where play is a string and dict
    is a dictionary with character names as keys.

    Returns users_and_plays (only the users that have examples),
    all_train_examples and all_test_examples.
    """
    all_train_examples = collections.defaultdict(list)
    all_test_examples = collections.defaultdict(list)

    def add_examples(example_dict, example_tuple_list):
        for play, character, sound_bite in example_tuple_list:
            example_dict[play_and_character(
                play, character)].append(sound_bite)

    users_and_plays = {}
    for play, characters in plays:
        for character, sound_bites in characters.items():
            examples = [(play, character, sound_bite)
                        for sound_bite in sound_bites]
            if len(examples) <= 2:
                # Skip characters with 2 lines or fewer: they cannot give
                # enough train and test lines.
                continue
            users_and_plays[play_and_character(play, character)] = play
            train_examples = examples
            if test_fraction > 0:
                num_test = max(int(len(examples) * test_fraction), 1)
                train_examples = examples[:-num_test]
                test_examples = examples[-num_test:]
                assert len(test_examples) == num_test
                assert len(train_examples) >= len(test_examples)
                add_examples(all_test_examples, test_examples)
            add_examples(all_train_examples, train_examples)
    return users_and_plays, all_train_examples, all_test_examples


def _write_data_by_character(examples, output_directory):
    """Writes a collection of data files by play & character."""
    os.makedirs(output_directory, exist_ok=True)
    for character_name, sound_bites in examples.items():
        filename = os.path.join(output_directory, character_name + '.txt')
        with open(filename, 'w', encoding='utf-8') as output:
            for sound_bite in sound_bites:
                output.write(sound_bite + '\n')


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        print('Usage: python preprocess_shakespeare.py <raw_file> <output_directory>')
        return 1
    input_filename, output_directory = argv
    print('Splitting .txt data between users')
    with open(input_filename, 'r', encoding='utf-8') as input_file:
        shakespeare_full = input_file.read()
    plays, discarded_lines = _split_into_plays(shakespeare_full)
    print('Discarded %d lines' % len(discarded_lines))
    users_and_plays, all_examples, _ = _get_train_test_by_character(
        plays, test_fraction=-1.0)

    os.makedirs(output_directory, exist_ok=True)
    with open(os.path.join(output_directory, 'users_and_plays.json'), 'w',
              encoding='utf-8') as ouf:
        json.dump(users_and_plays, ouf)

    _write_data_by_character(all_examples,
                             os.path.join(output_directory, USERS_DIR_NAME))
    print('Wrote %d users to %s' % (len(users_and_plays), output_directory))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
