import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import preprocess_shakespeare as ps  # noqa: E402


def _play(title, body):
    return ['\n', title + '\n', '\n', 'by William Shakespeare\n', '\n'] + body


# Header line, a "contents" section whose author line is skipped, then plays.
RAW = ''.join(
    ['header\n', 'CONTENTS\n', '\n', 'by William Shakespeare\n'] + ['\n'] * 3
    + _play('THE FIRST PLAY', [
        '  ROMEO. But soft, what light\n',
        '    through yonder window breaks?\n',
        '  ROMEO. It is the east.\n',
        '  Romeo. And Juliet is the sun.\n',
        '  JULIET. Ay me.\n',
        '  JULIET. O Romeo.\n',
        '  JULIET. Wherefore art thou.\n',
        '  NURSE. Madam!\n',
        'stray line\n',
    ])
)


def test_split_into_plays_groups_lines_by_character():
    plays, discarded = ps._split_into_plays(RAW)

    assert [title for title, _ in plays] == ['THE FIRST PLAY']
    characters = plays[0][1]
    # Continuation lines are kept and names are upper-cased.
    assert characters['ROMEO'] == [
        'But soft, what light', 'through yonder window breaks?',
        'It is the east.', 'And Juliet is the sun.']
    assert len(characters['JULIET']) == 3
    assert any(line.endswith('stray line') for line in discarded)


def test_users_and_plays_only_lists_users_with_data():
    plays, _ = ps._split_into_plays(RAW)
    users, train, test = ps._get_train_test_by_character(plays, test_fraction=-1)

    assert set(users) == set(train)
    assert 'THE_FIRST_PLAY_NURSE' not in users  # only one line
    assert users['THE_FIRST_PLAY_ROMEO'] == 'THE FIRST PLAY'
    assert test == {}


def test_train_test_split_keeps_last_lines_for_test():
    plays, _ = ps._split_into_plays(RAW)
    _, train, test = ps._get_train_test_by_character(plays, test_fraction=0.25)

    assert test['THE_FIRST_PLAY_ROMEO'] == ['And Juliet is the sun.']
    assert len(train['THE_FIRST_PLAY_ROMEO']) == 3


def test_play_and_character_removes_non_alphanumerics():
    assert ps.play_and_character("ALL'S WELL", 'FIRST LORD') == 'ALL_S_WELL_FIRST_LORD'


def test_main_creates_missing_output_directory(tmp_path):
    raw = tmp_path / 'raw.txt'
    raw.write_text(RAW, encoding='utf-8')
    out = tmp_path / 'does' / 'not' / 'exist'

    assert ps.main([str(raw), str(out)]) == 0

    users = json.loads((out / 'users_and_plays.json').read_text(encoding='utf-8'))
    files = os.listdir(out / ps.USERS_DIR_NAME)
    assert sorted(u + '.txt' for u in users) == sorted(files)


def test_main_without_arguments_returns_error():
    assert ps.main([]) == 1
