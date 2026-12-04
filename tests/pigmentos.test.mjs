// Testes automáticos do módulo de pigmentos do EspectraPigmentos
// Rodar: node --test tests/
// O módulo é lido direto do index.html publicado, sem cópias.
// Os valores de referência (referencia_pigmentos.json) foram gerados com scikit-learn 1.9 e SciPy 1.18
// por um script independente (validacao/referencia_pigmentos.py).

import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const html = readFileSync(new URL("../index.html", import.meta.url), "utf8");
const ini = html.indexOf("const Pig = (() =>");
const fim = html.indexOf("\n})();", ini) + 6;
assert.ok(ini > 0 && fim > ini, "módulo de pigmentos não encontrado no index.html");
const Pig = new Function(html.slice(ini, fim) + "; return Pig;")();
const ref = JSON.parse(readFileSync(new URL("./referencia_pigmentos.json", import.meta.url), "utf8"));

// dados sintéticos determinísticos (mesma fórmula de validacao/referencia_pigmentos.py)
const h = (i, j) => { const v = Math.sin(i * 12.9898 + j * 78.233 + 1) * 43758.5453; return v - Math.floor(v) - 0.5; };
const n = 40, p = 60, idx = k => Array.from({ length: k }, (_, i) => i);
const lat = idx(n).map(i => idx(3).map(k => 3 * h(i, 100 + k)));
const load = idx(3).map(k => idx(p).map(j => 3 * h(200 + k, j)));
ref.X = idx(n).map(i => idx(p).map(j => lat[i][0] * load[0][j] + lat[i][1] * load[1][j] + lat[i][2] * load[2][j] + 0.3 * h(i, 300 + j)));
ref.y = idx(n).map(i => 1.5 * lat[i][0] - 0.8 * lat[i][1] + 0.4 * lat[i][2] + 0.2 * h(i, 999));
ref.groups = idx(n).map(i => "G" + String(Math.floor(i / 4)).padStart(2, "0"));
ref.a = idx(30).map(i => h(i, 500));
ref.b = ref.a.map((v, i) => 0.6 * v + h(i, 501));
ref.wl = idx(1201).map(i => 400 + 0.5 * i);
ref.r = ref.wl.map(w => 0.05 + 0.45 / (1 + Math.exp(-(w - 715) / 12)) + 0.04 * Math.exp(-(((w - 550) / 30) ** 2)) + 0.03 * Math.exp(-(((w - 640) / 40) ** 2)));

const perto = (a, b, tol, msg) => assert.ok(Math.abs(a - b) <= tol * Math.max(1, Math.abs(b)), `${msg}: ${a} x ${b}`);

test("os 24 índices dão o mesmo valor das fórmulas publicadas", () => {
  const val = Pig.indices({ wl: ref.wl, val: ref.r });
  assert.equal(Pig.INDICES.length, 24);
  for (const [id, esperado] of Object.entries(ref.indices)) perto(val[id], esperado, 1e-9, id);
});

test("índice fica vazio quando a faixa medida não cobre os comprimentos de onda", () => {
  const corte = ref.wl.map((w, i) => [w, ref.r[i]]).filter(([w]) => w >= 460);
  const val = Pig.indices({ wl: corte.map(c => c[0]), val: corte.map(c => c[1]) });
  assert.ok(Number.isNaN(val.mND705) && Number.isNaN(val.SIPI));
  assert.ok(Number.isFinite(val.ARI));
});

test("correlação de Pearson, valor-p e Spearman iguais ao SciPy", () => {
  const r = Pig.pearson(ref.a, ref.b);
  perto(r, ref.pearson[0], 1e-12, "Pearson");
  perto(Pig.pval(r, ref.a.length), ref.pearson[1], 1e-6, "valor-p");
  perto(Pig.spearman(ref.a, ref.b), ref.spearman, 1e-12, "Spearman");
});

test("PLSR igual ao PLSRegression(scale=True) do scikit-learn", () => {
  const m = Pig.plsFit(ref.X, ref.y, 3);
  Pig.plsPredict(m, ref.X).forEach((v, i) => perto(v, ref.fit[i], 1e-9, `amostra ${i}`));
});

test("validação por grupos igual ao GroupKFold do scikit-learn", () => {
  const folds = Pig.groupfold(ref.groups, 5);
  Pig.cvPredict(ref.X, ref.y, 3, folds).forEach((v, i) => perto(v, ref.cv[i], 1e-9, `amostra ${i}`));
});

test("classes de confiança pelo RPD (Chang et al., 2001)", () => {
  assert.equal(Pig.classe(1.2).nivel, "bad");
  assert.equal(Pig.classe(1.6).txt, "separa alto e baixo (triagem)");
  assert.equal(Pig.classe(2.2).txt, "quantificação aproximada");
  assert.equal(Pig.classe(3).txt, "boa quantificação");
});

test("calibração encontra o sinal e mede o acerto em grupos novos", () => {
  const c = Pig.calibrate(ref.X, ref.y, { groups: ref.groups, maxNC: 8 });
  assert.ok(c.nc >= 1 && c.nc <= 8);
  assert.ok(c.grupo.r2 > 0.8, `R² em grupos novos = ${c.grupo.r2}`);
});
