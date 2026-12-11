# (WIP) Federated Learning for Text Generation
![Python 3](https://img.shields.io/badge/Python-3-red.svg)
![License](https://img.shields.io/badge/Code%20License-MIT-red.svg)

<img src="references/flow_fl.png" align="right" height=auto width=50%/>

## Describe Project
When a user is typing text on a mobile device it can be useful to suggest the next word as this will optimize typing time and also avoid possible errors. However, this data has private information, which limits its movement to a centralized environment. In this paper we will demonstrate how to predict the next word while guaranteeing users privacy without moving the data around.

## Objectives
The goal of this work is to predict the next word while ensuring data privacy. Shakespeare's plays will be used as input data. These will be obtained, described, pre-processed and explored for a better understanding. Next, the federation environment will be created where each character in Shakespeare's works will be a participating user, and their speeches will be the input dataset in the prediction model. From this scenario, in which data is only found on mobile devices, Federated Learning will be used to perform the model training in a shared way without moving the data to a centralized environment. For this, steps will be carried out to load a pre-trained global model from a central server, data pre-processing and model training on the user's own device. Then the model parameters will be forwarded to the central server to update the federated average and train the global model.

## Data Source
Data from [Project Gutenberg](https://www.gutenberg.org/): the 1994 edition of the complete works of Shakespeare (`1994-01-100.zip`). The original Gutenberg URL now returns 404, so `src/download_dataset.sh` downloads the [Internet Archive copy](https://web.archive.org/web/2019id_/http://www.gutenberg.org/files/100/old/1994-01-100.zip).

## Algorithms
- Exploration: n-gram counts, word clouds and LDA topic modeling (`scikit-learn`, `pyLDAvis`).
- Federation: one client per character, built by `src/preprocess_shakespeare.py`.
- Model (in progress): character-level text generation trained with Federated Averaging (FedAvg) in TensorFlow Federated.

## Quickstart
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

# download the raw data to data/raw/100.txt
bash src/download_dataset.sh -p data/raw

# split the text into one file per character (user)
python src/preprocess_shakespeare.py data/raw/100.txt data/federation

# run the tests
pytest
```

Then open the notebooks, in this order:
1. [Data understanding, data cleansing, data exploration](https://github.com/brunocampos01/federated-learning-for-text-generation/blob/main/notebooks/1-data-understanding_data-cleansing_data-exploration.ipynb)
2. [Prepare federation, preprocess data, model, fed-avg, retraining and evaluate](https://github.com/brunocampos01/federated-learning-for-text-generation/blob/main/notebooks/2-prepare-federation_preprocess-data_model_fed-avg_retraining-evaluate.ipynb) (WIP)

## Requirements
Supported versions:

| Requisite      | Version  |
|----------------|----------|
| Python         | 3.10 or 3.11 |
| OS             | Linux, macOS or WSL (`tensorflow-federated` has no Windows wheels) |
| CUDA (optional)| see [TensorFlow GPU support](https://www.tensorflow.org/install/pip) |



## Image Display

#### WordCloud
<img src="reports/romeo-wordcloud.png" align="center" height=auto width=70%/>

<img src="reports/juliet-wordcloud.png" align="center" height=auto width=70%/>

#### N-grams
<img src="reports/top_unigram.png" align="center" height=auto width=70%/>
<img src="reports/top_bigram.png" align="center" height=auto width=70%/>

---


<p  align="left">
    <br/>
	<a href="mailto:brunocampos01@gmail.com" target="_blank"><img src="https://github.com/brunocampos01/brunocampos01/blob/main/images/email.png" width="30">
	</a>
	<a href="https://stackoverflow.com/users/8329698/bruno-campos" target="_blank"><img src="https://github.com/brunocampos01/brunocampos01/blob/main/images/stackoverflow.png" width="30">
	</a>
	<a href="https://www.linkedin.com/in/brunocampos01" target="_blank"><img src="https://github.com/brunocampos01/brunocampos01/blob/main/images/linkedin.png" width="30">
	</a>
	<a href="https://github.com/brunocampos01" target="_blank"><img src="https://github.com/brunocampos01/brunocampos01/blob/main/images/github.png" width="30"></a>
	<a href="https://medium.com/@brunocampos01" target="_blank"><img src="https://github.com/brunocampos01/brunocampos01/blob/main/images/medium.png" width="30">
	</a>
    <a rel="license" href="http://creativecommons.org/licenses/by-sa/4.0/"><img alt="Creative Commons License" style="border-width:0" src="https://i.creativecommons.org/l/by-sa/4.0/88x31.png",  align="right" />
    </a>
    <br/>
</p>
