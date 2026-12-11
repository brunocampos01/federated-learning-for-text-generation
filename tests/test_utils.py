import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

pd = pytest.importorskip('pandas')
pytest.importorskip('sklearn')
pytest.importorskip('seaborn')
import matplotlib  # noqa: E402

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

import utils  # noqa: E402


def test_path_to_work_moves_up_from_notebooks(tmp_path, monkeypatch):
    notebooks = tmp_path / 'notebooks'
    notebooks.mkdir()
    monkeypatch.chdir(notebooks)

    utils.path_to_work('notebooks')

    assert os.getcwd() == str(tmp_path)


def test_path_to_work_stays_elsewhere(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    utils.path_to_work('notebooks')

    assert os.getcwd() == str(tmp_path)


def test_save_dataframe_writes_csv_inside_directory(tmp_path):
    utils.save_dataframe(pd.DataFrame({'a': [1]}), 'out', path=str(tmp_path / 'x'))

    assert (tmp_path / 'x' / 'out.csv').read_text(encoding='utf8').splitlines() == ['a', '1']


def test_save_image_uses_given_path(tmp_path):
    fig, ax = plt.subplots()

    utils.save_image(ax, 'img', path=str(tmp_path / 'reports'))

    assert (tmp_path / 'reports' / 'img.png').exists()


def test_create_bag_of_words_and_top_n():
    bag = utils.create_bag_of_words(['romeo romeo juliet', 'romeo the'], ngram=1)

    assert utils.get_top_n_words(bag, 1) == [('romeo', 3)]
    assert 'the' not in dict(bag)  # stop word
