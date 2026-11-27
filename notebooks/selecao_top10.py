"""Seleção do Top-10 não redundante, para usar DENTRO de um pipeline do scikit-learn.

É a mesma regra de `Feature_selection.ipynb`, mas refeita a cada chamada de `fit`. Dentro de uma
validação cruzada, isso quer dizer que cada fold escolhe os 10 atributos só com os pacientes do
treino daquele fold, e os pacientes de validação não participam da escolha.

Regra: padroniza os atributos, ordena pela informação mútua com o diagnóstico (maior primeiro) e
mantém só os atributos com |r| <= `limiar_corr` com todos os já mantidos. Fica com os `k` primeiros.
"""
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_selection import mutual_info_classif
from sklearn.preprocessing import StandardScaler


class Top10NaoRedundante(BaseEstimator, TransformerMixin):
    def __init__(self, k=10, limiar_corr=0.85, random_state=42):
        self.k = k
        self.limiar_corr = limiar_corr
        self.random_state = random_state

    def fit(self, X, y):
        X = pd.DataFrame(X)
        Xp = pd.DataFrame(StandardScaler().fit_transform(X), columns=X.columns)
        relevancia = pd.Series(mutual_info_classif(Xp, np.asarray(y), random_state=self.random_state),
                               index=Xp.columns).sort_values(ascending=False)
        corr = Xp.corr().abs()
        mantidos = []
        for atributo in relevancia.index:
            if all(corr.loc[atributo, m] <= self.limiar_corr for m in mantidos):
                mantidos.append(atributo)
        self.colunas_ = mantidos[: self.k]
        self.n_features_in_ = X.shape[1]
        return self

    def transform(self, X):
        return pd.DataFrame(X)[self.colunas_]

    def get_feature_names_out(self, input_features=None):
        return np.array(self.colunas_, dtype=object)
