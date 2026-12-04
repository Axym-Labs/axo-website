// Export Figure 1 of the technical report (figures/central-comparison.tex in AxoSim-paper, the pentagon
// comparison of the AxoSim models, the AxoBench baselines and the CoreNEURON simulator) as light and dark
// SVG and PNG for the overview page. The plotted values come from the report
// (reproducibility/central_figure_values.py); this script only recolours and converts.
//   node scripts/sync-report-figure.mjs [path/to/AxoSim-paper]      (needs tectonic and pdftocairo)
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { execFileSync } from 'node:child_process';

const root = resolve(import.meta.dirname, '..');
const report = resolve(process.argv[2] || join(root, '../AxoSim-paper'));
const temp = mkdtempSync(join(tmpdir(), 'axo-docs-figure-'));
const env = { ...process.env, SOURCE_DATE_EPOCH: '1788134400' };
mkdirSync(join(temp, 'assets/fonts'), { recursive: true });
mkdirSync(join(root, 'public/figures'), { recursive: true });
copyFileSync(join(report, 'figures/central-comparison.tex'), join(temp, 'figure.tex'));
for (const name of ['Inter-Regular.ttf', 'Inter-SemiBold.ttf', 'OFL.txt']) {
  copyFileSync(join(report, 'assets/fonts', name), join(temp, 'assets/fonts', name));
}
// Light: the brand ramp, darkest for the small model, whose polygon has the largest area, and lightest for
// the large model. Dark: the same order of emphasis, brightest for small.
const themes = {
  light: { primary: '3F007D', secondary: '6950A3', light: '9E9AC8', ink: '171717', grid: 'D9D9DF', reference: '919191' },
  dark: { primary: 'DCDCEC', secondary: '9E9AC8', light: '6950A3', ink: 'ECECEC', grid: '414145', reference: 'A3A3A3' },
};
for (const [theme, c] of Object.entries(themes)) {
  writeFileSync(join(temp, 'main.tex'), String.raw`\documentclass[tikz,border=8pt]{standalone}
\usepackage{xcolor}
\definecolor{AxymPrimary}{HTML}{${c.primary}}
\definecolor{AxymSecondary}{HTML}{${c.secondary}}
\definecolor{AxymLight}{HTML}{${c.light}}
\definecolor{AxymInk}{HTML}{${c.ink}}
\definecolor{RadarGridInk}{HTML}{${c.grid}}
\definecolor{RadarReferenceInk}{HTML}{${c.reference}}
\begin{document}
\input{figure.tex}
\end{document}
`);
  execFileSync('tectonic', ['-X', 'compile', 'main.tex'], { cwd: temp, env, stdio: 'inherit' });
  const stem = theme === 'light' ? 'central-comparison' : 'central-comparison-dark';
  const svg = join(root, 'public/figures', `${stem}.svg`);
  execFileSync('pdftocairo', ['-svg', join(temp, 'main.pdf'), svg]);
  execFileSync('pdftocairo', ['-png', '-transp', '-singlefile', '-scale-to', '1800', join(temp, 'main.pdf'), join(root, 'public/figures', stem)]);
  const vector = readFileSync(svg, 'utf8').replace(/(<svg\b[^>]*>)/, `$1
<title>AxoSim, the AxoBench baselines and the CoreNEURON simulator compared (${theme} theme)</title>
<desc>AxoSim large, medium and small, Branch-ELM, the TCN and CoreNEURON on five axes: inference throughput, event fidelity, subthreshold fidelity, Mean F1 over 0-5 ms and history throughput. Values and mappings are in the technical report's appendix.</desc>`);
  writeFileSync(svg, vector);
  console.log(`wrote public/figures/${stem}.svg and .png`);
}
