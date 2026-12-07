<?php $copy=$marketingContent[$path] ?? null; if($copy): ?>
<section class="section soft"><article class="container narrow legal-copy">
<h2><?= e($copy['heading']) ?></h2>
<?php foreach($copy['sections'] as $heading=>$paragraph): ?>
<section><h3><?= e($heading) ?></h3><p><?= e($paragraph) ?></p></section>
<?php endforeach; ?>
<nav class="guide-related" aria-label="Pour préparer votre trajet">
<?php foreach($copy['links'] as $href=>$label): ?><a href="<?= e($href) ?>"><?= e($label) ?> <?= icon('arrow') ?></a><?php endforeach; ?>
</nav></article></section>
<?php endif; ?>
