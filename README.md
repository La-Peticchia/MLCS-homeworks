# Machine Learning in Cyber Security: Homeworks

Four homeworks from the course Machine Learning in Cyber Security (T-710-MLCS, Reykjavik University, fall 2026), on machine learning applied to security problems, from spam filtering to attacks on the models themselves. Each folder is independent and holds one notebook with its outputs, while the figures are saved in `Results/`.

| Homework | Task | Dataset | Main result |
|---|---|---|---|
| [1](Homework_1/SpamDecOnLingSpam.ipynb) | Spam detection | Ling-Spam | Random Forest, F1 0.981 |
| [2](Homework_2/CIC-IDS_intrusion_detect.ipynb) | Network intrusion detection | CIC-IDS-2017 | Decision Tree, macro-F1 0.997 on a random split, 0.409 on a day-based one |
| [3](Homework_3/app_class.ipynb) | Malware family classification | Windows API call traces | Random Forest on hashed n-grams, macro-F1 0.664 |
| [4](Homework_4/adv_benchmarks.ipynb) | Adversarial attacks on image classifiers | MNIST | FGSM examples built on one CNN fool another 89.5% of the time (ε = 0.3) |

## Setup

The notebooks were run with Python 3.13: 1 and 2 locally, 3 and 4 on Google Colab. Every homework pins its own versions, so a separate environment for each one avoids conflicts:

```
cd Homework_1
pip install -r requirements.txt jupyter
```

The notebooks use relative paths, so they have to be started from their own folder. The datasets are not included because of their size and because they belong to their authors; each section below links the original source when it is public.

## Homework 1 - Spam Detection

We compare Naive Bayes, KNN, Logistic Regression and Random Forest on a bag of the 2,000 most frequent words, tuning one hyperparameter per model. The test set holds 260 mails, half of them spam.

| Model | Accuracy | Precision | Recall | F1 | ROC AUC |
|---|---|---|---|---|---|
| Naive Bayes | 0.9615 | **0.9918** | 0.9308 | 0.9603 | **0.9978** |
| KNN (`k = 11`) | 0.9192 | 0.8707 | 0.9846 | 0.9242 | 0.9653 |
| Logistic Regression (`C = 100`) | 0.9731 | 0.9695 | 0.9769 | 0.9732 | 0.9960 |
| Random Forest (`max_features = 0.01`) | **0.9808** | 0.9699 | **0.9923** | **0.9810** | 0.9965 |

Random Forest is the best compromise, but its lead over Logistic Regression is only two mails. Naive Bayes is preferable when losing a legitimate mail is the worst outcome, since it has the highest precision (0.9918).

**Data:** a subset of 962 mails from [Ling-Spam](http://www.aueb.gr/users/ion/data/lingspam_public.tar.gz) [1].

## Homework 2 - Intrusion Detection

We classify network flows as `Benign`, `DoS`, `Scan` or `Exploit`, merging the original labels into these four groups. The same models are tested on two splits: a random one, and one that trains on Monday to Wednesday and tests on Thursday and Friday.

| Macro-F1 | Random split | Day split |
|---|---|---|
| Decision Tree | 0.9969 | **0.4090** |
| Random Forest | **0.9972** | 0.2892 |

The near-perfect scores of the random split come from having flows of the same attack in both training and test. With the day split the models face attacks they have never seen, and macro-F1 drops from 0.997 to 0.409. Part of this drop is structural: port scans were captured only on Friday, so `Scan` is missing from the training days and its recall is 0.

**Data:** [CIC-IDS-2017](https://www.unb.ca/cic/datasets/ids-2017.html) [2].

## Homework 3 - Malware Family Classification

We assign malware to one of eight families from the Windows API calls it made in a sandbox. Runs of the same call are collapsed and duplicate traces are removed before splitting, since the same sample in both parts would inflate the score.

| Model | Features | Macro-F1 |
|---|---|---|
| Random Forest | hashed n-grams | **0.6636** |
| Logistic Regression | hashed n-grams | 0.6429 |
| Random Forest | bag of calls | 0.6343 |
| Gradient Boosting | bag of calls | 0.6267 |
| Logistic Regression | bag of calls | 0.5677 |
| KNN | bag of calls | 0.5349 |
| LSTM | call sequence | 0.4723 |

Local call order helps: moving from single calls to n-grams raises Random Forest from 0.634 to 0.664. The LSTM reads the whole order but stays behind at 0.472, and only a few configurations were tried; its score also changes between runs, from ~0.47 to ~0.51.

The best model, retrained on all the traces, is saved in `model.joblib` and can be used without the dataset. The input has one trace per line, as comma-separated call IDs, and the output is one family per line:

```
python classify-trace.py traces.csv
```

`requirements.txt` covers this script and `train_model.py`, which retrains the model. The notebook also needs `pandas`, `matplotlib`, `seaborn`, `tensorflow` and `keras`.

**Data:** 6,396 pre-recorded traces.

## Homework 4 - Adversarial Examples

We train two CNNs on MNIST, A (98.75% test accuracy) and B (99.27%), and attack them with the Adversarial Robustness Toolbox (ART) [4]. FGSM [5] only has to cause any error, while JSMA [6] and Carlini L2 [7] must reach a chosen target class.

| Attack success (%) | Model A | Model B |
|---|---|---|
| FGSM, ε = 0.1 | 36.8 | 51.6 |
| FGSM, ε = 0.2 | 71.1 | 85.1 |
| FGSM, ε = 0.3 | 80.9 | 89.3 |
| JSMA | 97.8 | 82.2 |
| Carlini L2 | 62.2 | 57.8 |

Higher accuracy does not mean higher robustness: B is easier to fool than A with FGSM, yet harder with the two targeted attacks, so a single attack is not enough to judge a model. Attacks also transfer: at ε = 0.3, the examples built on A fool B 89.5% of the time, as often as those built on B itself (89.3%).

**Data:** MNIST [8]. The trained models are in `Models/`.

## References

1. I. Androutsopoulos, J. Koutsias, K. V. Chandrinos, G. Paliouras, C. D. Spyropoulos. [An Evaluation of Naive Bayesian Anti-Spam Filtering](https://arxiv.org/abs/cs/0006013). 2000.
2. I. Sharafaldin, A. Habibi Lashkari, A. A. Ghorbani. Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization. ICISSP, 2018.
3. F. O. Catak, A. F. Yazı. [A Benchmark API Call Dataset for Windows PE Malware Classification](https://arxiv.org/abs/1905.01999). 2019.
4. M.-I. Nicolae et al. [Adversarial Robustness Toolbox v1.0.0](https://arxiv.org/abs/1807.01069). 2018. Model A is adapted from the [ART Keras example](https://github.com/Trusted-AI/adversarial-robustness-toolbox/blob/main/examples/get_started_keras.py) (MIT license).
5. I. J. Goodfellow, J. Shlens, C. Szegedy. [Explaining and Harnessing Adversarial Examples](https://arxiv.org/abs/1412.6572). ICLR, 2015.
6. N. Papernot et al. [The Limitations of Deep Learning in Adversarial Settings](https://arxiv.org/abs/1511.07528). EuroS&P, 2016.
7. N. Carlini, D. Wagner. [Towards Evaluating the Robustness of Neural Networks](https://arxiv.org/abs/1608.04644). IEEE S&P, 2017.
8. Y. LeCun, L. Bottou, Y. Bengio, P. Haffner. Gradient-Based Learning Applied to Document Recognition. Proceedings of the IEEE, 1998.

## License

The code is released under the [MIT license](LICENSE). The datasets keep the terms of their authors.
