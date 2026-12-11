"""Helpers shared by the notebooks."""
import os
from typing import Iterable, List, Optional, Tuple

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.feature_extraction.text import CountVectorizer


def path_to_work(end_directory: str = 'notebooks') -> str:
    """Moves to the project root when called from `end_directory`."""
    curr_dir = os.getcwd()

    if os.path.basename(curr_dir) == end_directory:
        os.chdir('..')
        return f'Changed directory from {curr_dir} to {os.getcwd()}'
    return f'Current working directory: {curr_dir}'


def plot_box_plot(df: pd.DataFrame, data_set_name: str,
                  xlim: Optional[Tuple[float, float]] = None) -> None:
    """Shows a horizontal seaborn boxplot with one box per column of `df`.

    Args:
        df: data to plot
        data_set_name: name shown in the title
        xlim: lower and upper x-limits
    """
    ax = sns.boxplot(data=df, orient='h', palette='Set2', notch=False)
    if xlim is not None:
        ax.set_xlim(*xlim)

    ax.set_title(f"Horizontal Boxplot {data_set_name}")
    ax.set_ylabel('Dependent Variables')
    ax.set_xlabel('Measurement x')
    plt.show()


def save_image(img, name: str, path: str = 'reports') -> str:
    """Saves a matplotlib Figure or Axes as `<path>/<name>.png`."""
    os.makedirs(path, exist_ok=True)
    fig = img.get_figure() if hasattr(img, 'get_figure') else img
    filename = os.path.join(path, f'{name}.png')
    fig.savefig(filename)
    return f'Image saved at {filename}'


def save_dataframe(df: pd.DataFrame, name: str,
                   path: str = 'data/cleansing') -> str:
    """Saves `df` as `<path>/<name>.csv`."""
    os.makedirs(path, exist_ok=True)
    filename = os.path.join(path, f'{name}.csv')
    df.to_csv(path_or_buf=filename, sep=',', index=False, encoding='utf8')
    return f'Data saved at {filename}'


def create_bag_of_words(list_words: Iterable[str],
                        ngram: int) -> List[Tuple[str, int]]:
    """Counts every n-gram (English stop words removed) in `list_words`."""
    vec = CountVectorizer(ngram_range=(ngram, ngram),
                          stop_words='english',
                          lowercase=True)

    bag_of_words = vec.fit_transform(list_words)
    sum_words = bag_of_words.sum(axis=0)

    return [(word, int(sum_words[0, idx]))
            for word, idx in vec.vocabulary_.items()]


def get_top_n_words(bag_of_words: List[Tuple[str, int]],
                    n_elements: int) -> List[Tuple[str, int]]:
    return sorted(bag_of_words, key=lambda x: x[1], reverse=True)[:n_elements]
