"""Gera os valores de referência do módulo de pigmentos (tests/referencia_pigmentos.json).

Implementação independente, sem usar o código do EspectraPigmentos:
- índices: fórmulas dos artigos originais, em NumPy;
- correlações: SciPy (pearsonr, spearmanr);
- PLSR: scikit-learn PLSRegression(scale=True) e GroupKFold.

Rodar: python3 referencia_pigmentos.py  (testado com scikit-learn 1.9.1 e SciPy 1.18.1)
"""
import json
import numpy as np
from sklearn.cross_decomposition import PLSRegression
from sklearn.model_selection import GroupKFold
from scipy import stats

# dados sintéticos determinísticos (a mesma fórmula está em tests/pigmentos.test.mjs)
def h(i, j):
    v = np.sin(i * 12.9898 + j * 78.233 + 1) * 43758.5453
    return v - np.floor(v) - 0.5

n, p = 40, 60
lat = np.array([[3 * h(i, 100 + k) for k in range(3)] for i in range(n)])
load = np.array([[3 * h(200 + k, j) for j in range(p)] for k in range(3)])
X = lat @ load + 0.3 * np.array([[h(i, 300 + j) for j in range(p)] for i in range(n)])
y = lat @ np.array([1.5, -0.8, 0.4]) + 0.2 * np.array([h(i, 999) for i in range(n)])
groups = [f"G{i // 4:02d}" for i in range(n)]

fit = PLSRegression(n_components=3, scale=True).fit(X, y).predict(X).ravel()
cv = np.full(n, np.nan)
for tr, te in GroupKFold(5).split(X, y, groups):
    cv[te] = PLSRegression(n_components=3, scale=True).fit(X[tr], y[tr]).predict(X[te]).ravel()

a = np.array([h(i, 500) for i in range(30)])
b = a * 0.6 + np.array([h(i, 501) for i in range(30)])
pr = stats.pearsonr(a, b)
sp = stats.spearmanr(a, b)

# espectro sintético de folha, 400-1000 nm
wl = np.arange(400, 1000.01, 0.5)
r = (0.05 + 0.45 / (1 + np.exp(-(wl - 715) / 12)) + 0.04 * np.exp(-((wl - 550) / 30) ** 2)
     + 0.03 * np.exp(-((wl - 640) / 40) ** 2))
A = lambda x: np.interp(x, wl, r)                      # refletância num comprimento de onda
M = lambda c, h: r[(wl >= c - h) & (wl <= c + h)].mean()  # média numa faixa
R550, R670, R700, R800 = A(550), A(670), A(700), A(800)
osavi = 1.16 * (R800 - R670) / (R800 + R670 + 0.16)
I = {
    "ARI": 1 / A(550) - 1 / A(700),                                   # Gitelson et al. 2001
    "mARI": (1 / A(550) - 1 / A(700)) * M(775, 25),                   # Gitelson et al. 2006
    "ACI": M(649.5, 49.5) / M(549.5, 49.5),                           # van den Berg & Perkins 2005
    "NARI": (1 / A(550) - 1 / A(700)) / (1 / A(550) + 1 / A(700)),    # Bayle et al. 2019
    "NDAI": (M(664, 12.5) - M(516, 20)) / (M(664, 12.5) + M(516, 20)),  # Kim & van Iersel 2023
    "CRI550": 1 / A(510) - 1 / A(550),                                # Gitelson et al. 2002
    "CRI700": 1 / A(510) - 1 / A(700),                                # Gitelson et al. 2002
    "PSRI": (A(680) - A(500)) / A(750),                               # Merzlyak et al. 1999
    "mCRI550": (1 / A(510) - 1 / A(550)) * M(775, 25),                # Gitelson et al. 2006
    "CARI-car": A(720) / A(521) - 1,                                  # Zhou et al. 2017
    "SIPI": (A(800) - A(445)) / (A(800) - A(680)),                    # Peñuelas et al. 1995
    "PSNDc": (A(800) - A(470)) / (A(800) + A(470)),                   # Blackburn 1998
    "CIred-edge": M(775, 25) / A(710) - 1,                            # Gitelson et al. 2003
    "CIgreen": M(775, 25) / A(550) - 1,                               # Gitelson et al. 2003
    "mND705": (A(750) - A(705)) / (A(750) + A(705) - 2 * A(445)),     # Sims & Gamon 2002
    "MTCI": (A(753.75) - A(708.75)) / (A(708.75) - A(681.25)),        # Dash & Curran 2004
    "NDRE": (A(790) - A(720)) / (A(790) + A(720)),                    # Gitelson & Merzlyak 1994
    "REP": 700 + 40 * ((A(670) + A(780)) / 2 - A(700)) / (A(740) - A(700)),  # Guyot & Baret 1988
    "MCARI/OSAVI": ((R700 - R670) - 0.2 * (R700 - R550)) * (R700 / R670) / osavi,  # Daughtry et al. 2000
    "TCARI/OSAVI": 3 * ((R700 - R670) - 0.2 * (R700 - R550) * (R700 / R670)) / osavi,  # Haboudane et al. 2002
    "CIant550": 1 - A(550) / M(775, 25),                              # Huang et al. 2014
    "CIant705": 1 - A(705) / M(775, 25),                              # Huang et al. 2014
    "mSR705": (A(750) - A(445)) / (A(705) - A(445)),                  # Sims & Gamon 2002
    "DD": (A(749) - A(720)) - (A(701) - A(672)),                      # le Maire et al. 2004
    "Datt": (A(850) - A(710)) / (A(850) - A(680)),                    # Datt 1999
    "VOG1": A(740) / A(720),                                          # Vogelmann et al. 1993
    "GNDVI": (A(750) - A(550)) / (A(750) + A(550)),                   # Gitelson et al. 1996
    "PSSRa": A(800) / A(680),                                         # Blackburn 1998
    "PSSRb": A(800) / A(635),                                         # Blackburn 1998
    "PSNDa": (A(800) - A(680)) / (A(800) + A(680)),                   # Blackburn 1998
    "PSNDb": (A(800) - A(635)) / (A(800) + A(635)),                   # Blackburn 1998
    "RARSa": A(675) / A(700),                                         # Chappelle et al. 1992
    "RARSb": A(675) / (A(650) * A(700)),                              # Chappelle et al. 1992
    "RARSc": A(760) / A(500),                                         # Chappelle et al. 1992
    "IRECI": (A(783) - A(665)) / (A(705) / A(740)),                   # Frampton et al. 2013
    "S2REP": 705 + 35 * ((A(665) + A(783)) / 2 - A(705)) / (A(740) - A(705)),  # Frampton et al. 2013
    "PSSRc": A(800) / A(470),                                         # Blackburn 1998
    "NPCI": (A(680) - A(430)) / (A(680) + A(430)),                    # Peñuelas et al. 1994
    "CCI": (A(531) - A(645)) / (A(531) + A(645)),                     # Gamon et al. 2016
    "PRI": (A(531) - A(570)) / (A(531) + A(570)),                     # Gamon et al. 1992
    "NDVI": (A(800) - A(670)) / (A(800) + A(670)),                    # Rouse et al. 1974
}

json.dump({"fit": fit.tolist(), "cv": cv.tolist(), "pearson": [pr.statistic, pr.pvalue],
           "spearman": sp.statistic, "indices": I},
          open("../tests/referencia_pigmentos.json", "w"))
print("referência gravada:", len(I), "índices")
