---
title: Downloads
description: Signatures, parameters, return values, and source for downloads.
section: AxoBench API
apiGroup: Data
order: 305.5
---

## Overview

Download AxoBench v2 and the population contexts from the Hugging Face Hub. A variant lands in <root>/<variant> with its cell index (morphologies.json and the reconstructions); folders whose manifest lists only present files are skipped, so repeated calls work offline. [Single-neuron traces](/axobench/single-neuron/#download) shows the commands.

Source revision: `a2be1cbaa9fb`. [Export index](/axobench-api/).

<section class="api-symbol" id="hub-download-dataset">

## download_dataset

<div class="api-signature">

```python
axobench.hub.download_dataset(root: str | Path | None=None, *, variant: str=DEFAULT_VARIANT, splits: Iterable[str]=('val',), interventions: Iterable[str] | Literal['all'] | None='all', revision: str | None=None, max_workers: int=8) -> Path
```

[Source](https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/hub.py#L72-L120)

</div>

Download splits and out-of-distribution folders of one AxoBench v2 variant. The defaults fetch the validation split and all pairs of the minimal variant (about 6 GB).

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>root</code> <span class="api-type">str | Path | None</span></dt>
<dd><span class="api-default">default=None.</span> Download directory; the data land in &lt;root&gt;/&lt;variant&gt;. None uses default_data_dir() / &#x27;v2&#x27;.</dd>
<dt><code>variant</code> <span class="api-type">str</span></dt>
<dd><span class="api-default">keyword-only, default=DEFAULT_VARIANT = &#x27;minimal&#x27;.</span> &#x27;minimal&#x27; (2,000 training traces per cell) or &#x27;full&#x27; (8,000).</dd>
<dt><code>splits</code> <span class="api-type">Iterable[str]</span></dt>
<dd><span class="api-default">keyword-only, default=(&#x27;val&#x27;,).</span> Splits among &#x27;train&#x27;, &#x27;val&#x27; and &#x27;test&#x27;.</dd>
<dt><code>interventions</code> <span class="api-type">Iterable[str] | Literal[&#x27;all&#x27;] | None</span></dt>
<dd><span class="api-default">keyword-only, default=&#x27;all&#x27;.</span> Out-of-distribution folders by name (inh_dropout_p35) or by condition, which selects its three doses; &#x27;all&#x27; or None for none.</dd>
<dt><code>revision</code> <span class="api-type">str | None</span></dt>
<dd><span class="api-default">keyword-only, default=None.</span> Hub branch, tag or commit.</dd>
<dt><code>max_workers</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">keyword-only, default=8.</span> Parallel downloads.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>root</code> <span class="api-type">Path</span></dt>
<dd>The variant&#x27;s dataset root.</dd>
</dl>

</section>

<section class="api-symbol" id="hub-download-population-dataset">

## download_population_dataset

<div class="api-signature">

```python
axobench.hub.download_population_dataset(root: str | Path | None=None, *, splits: Iterable[str]=POPULATION_SPLITS, revision: str | None=None, max_workers: int=8) -> Path
```

[Source](https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/hub.py#L123-L134)

</div>

Download the population-context corpus (train and val) and return its root.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>root</code> <span class="api-type">str | Path | None</span></dt>
<dd><span class="api-default">default=None.</span> Download directory; None uses default_data_dir() / &#x27;population&#x27;.</dd>
<dt><code>splits</code> <span class="api-type">Iterable[str]</span></dt>
<dd><span class="api-default">keyword-only, default=POPULATION_SPLITS = (&#x27;train&#x27;, &#x27;val&#x27;).</span> Splits among &#x27;train&#x27; and &#x27;val&#x27;.</dd>
<dt><code>revision</code> <span class="api-type">str | None</span></dt>
<dd><span class="api-default">keyword-only, default=None.</span> Hub branch, tag or commit.</dd>
<dt><code>max_workers</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">keyword-only, default=8.</span> Parallel downloads.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>root</code> <span class="api-type">Path</span></dt>
<dd>The corpus root.</dd>
</dl>

</section>

<section class="api-symbol" id="hub-default-data-dir">

## default_data_dir

<div class="api-signature">

```python
axobench.hub.default_data_dir() -> Path
```

[Source](https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/hub.py#L62-L69)

</div>

The data directory: $AXOBENCH_DATA_DIR, else $XDG_CACHE_HOME/axobench, else ~/.cache/axobench.

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>path</code> <span class="api-type">Path</span></dt>
<dd></dd>
</dl>

</section>

<section class="api-symbol" id="hub-folder-is-complete">

## folder_is_complete

<div class="api-signature">

```python
axobench.hub.folder_is_complete(path: str | Path) -> bool
```

[Source](https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/hub.py#L137-L148)

</div>

Whether a folder has a manifest and every shard file it lists.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>path</code> <span class="api-type">str | Path</span></dt>
<dd><span class="api-default">required.</span> Folder.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>complete</code> <span class="api-type">bool</span></dt>
<dd></dd>
</dl>

</section>

<section class="api-symbol" id="hub-constants">

## Constants

<dl class="api-attributes">
<dt id="hub-repo-id"><code>REPO_ID = &#x27;Axym-Labs/axobench&#x27;</code></dt>
<dd>Hugging Face dataset repository of AxoBench v2. <a href="https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/hub.py#L32-L32">Source</a></dd>
<dt id="hub-population-repo-id"><code>POPULATION_REPO_ID = &#x27;Axym-Labs/axobench-population&#x27;</code></dt>
<dd>Hugging Face dataset repository of the population contexts. <a href="https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/hub.py#L33-L33">Source</a></dd>
<dt id="hub-variants"><code>VARIANTS = (&#x27;minimal&#x27;, &#x27;full&#x27;)</code></dt>
<dd>Variants of AxoBench v2. <a href="https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/hub.py#L35-L35">Source</a></dd>
<dt id="hub-default-variant"><code>DEFAULT_VARIANT = &#x27;minimal&#x27;</code></dt>
<dd>Variant downloaded by default. <a href="https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/hub.py#L36-L36">Source</a></dd>
<dt id="hub-public-splits"><code>PUBLIC_SPLITS = (&#x27;train&#x27;, &#x27;val&#x27;, &#x27;test&#x27;)</code></dt>
<dd>Splits of a variant. <a href="https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/hub.py#L49-L49">Source</a></dd>
<dt id="hub-population-splits"><code>POPULATION_SPLITS = (&#x27;train&#x27;, &#x27;val&#x27;)</code></dt>
<dd>Splits of the population contexts. <a href="https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/hub.py#L50-L50">Source</a></dd>
<dt id="hub-intervention-doses"><code>INTERVENTION_DOSES = {&#x27;event_dropout&#x27;, &#x27;exc_dropout&#x27;, &#x27;inh_dropout&#x27;, &#x27;temporal_jitter&#x27;, &#x27;site_silence&#x27;}</code></dt>
<dd>Out-of-distribution conditions and their dose suffixes. <a href="https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/hub.py#L38-L44">Source</a></dd>
<dt id="hub-data-dir-env"><code>DATA_DIR_ENV = &#x27;AXOBENCH_DATA_DIR&#x27;</code></dt>
<dd>Environment variable that sets the data directory. <a href="https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/hub.py#L51-L51">Source</a></dd>
</dl>

</section>
