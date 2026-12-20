/* "Copy as Markdown" and "View as Markdown" at the top of every page. The Markdown of a page
 * is built beside it (hooks/markdown_source.py), at <page>/index.md. */
(function () {
  function sourceUrl() {
    var path = window.location.pathname
    if (!path.endsWith('/')) path = path.replace(/[^/]*$/, '')
    return path + 'index.md'
  }

  function button(label, icon) {
    var el = document.createElement(label === 'View as Markdown' ? 'a' : 'button')
    el.className = 'mth-md__button'
    el.innerHTML = icon + '<span>' + label + '</span>'
    return el
  }

  var COPY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M19 21H8V7h11m0-2H8a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2m-3-4H4a2 2 0 0 0-2 2v14h2V3h12z"/></svg>'
  var VIEW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M20.56 18H3.44C2.65 18 2 17.37 2 16.59V7.41C2 6.63 2.65 6 3.44 6h17.12c.79 0 1.44.63 1.44 1.41v9.18c0 .78-.65 1.41-1.44 1.41M6.81 15.19v-3.66l1.92 2.35 1.92-2.35v3.66h1.93V8.81h-1.93l-1.92 2.35-1.92-2.35H4.89v6.38zM19.69 12h-1.92V8.81h-1.92V12h-1.93l2.89 3.28z"/></svg>'

  function mount() {
    var article = document.querySelector('.md-content__inner')
    if (!article || article.querySelector('.mth-md')) return
    var bar = document.createElement('div')
    bar.className = 'mth-md'
    var copy = button('Copy as Markdown', COPY)
    copy.type = 'button'
    copy.addEventListener('click', function () {
      var label = copy.querySelector('span')
      fetch(sourceUrl())
        .then(function (response) {
          if (!response.ok) throw new Error('no source')
          return response.text()
        })
        .then(function (text) { return navigator.clipboard.writeText(text) })
        .then(function () { label.textContent = 'Copied' }, function () { label.textContent = 'Could not copy' })
        .then(function () { setTimeout(function () { label.textContent = 'Copy as Markdown' }, 1800) })
    })
    var view = button('View as Markdown', VIEW)
    view.href = sourceUrl()
    bar.appendChild(copy)
    bar.appendChild(view)
    article.insertBefore(bar, article.firstChild)
  }

  // With instant navigation the page changes without a load: Material announces each one.
  if (window.document$ && window.document$.subscribe) window.document$.subscribe(mount)
  else document.addEventListener('DOMContentLoaded', mount)
})()
