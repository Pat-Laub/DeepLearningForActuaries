-- A slide that carries on from the one before has a blank title, the same title
-- again, or "(continued)". On the web page the text just carries on, so only the
-- title's id is kept, for links to it.
local last = {}

function Header(header)
  local title = pandoc.utils.stringify(header):gsub('%s*%([Cc]ont[^%s)]*%)$', '')
  if #header.content == 0 or header.level == last.level and title == last.title then
    return pandoc.Div({}, { id = header.identifier })
  end
  last = { level = header.level, title = title }
end

-- A space added by hand to fill out a slide: a <br> on its own, or an empty div
-- with a height.
local function is_spacer(block)
  if block.t == 'Div' then
    return #block.content == 0 and (block.attributes.style or ''):match('^height:')
  elseif block.t == 'RawBlock' then
    return block.text:match('^<div style="height:[^>]*></div>%s*$') or block.text:match('^<br[^>]*>%s*$')
  elseif block.t ~= 'Para' and block.t ~= 'Plain' or #block.content == 0 then
    return false
  end
  for _, inline in ipairs(block.content) do
    local is_break = inline.t == 'RawInline' and inline.text:match('^</?br')
    if not is_break and inline.t ~= 'SoftBreak' and inline.t ~= 'Space' then return false end
  end
  return true
end

function Blocks(blocks)
  return blocks:filter(function(block) return not is_spacer(block) end)
end

local function contents(block)
  local found = {}
  local function raw(el)
    if el.text:match('<iframe') or el.text:match('<video') then found.picture = true end
  end
  block:walk({
    Image = function() found.picture = true end, RawInline = raw, RawBlock = raw,
    CodeBlock = function() found.code = true end,
  })
  return found
end

-- Columns line up at the top, except one that starts with a space, which was
-- there to centre it, and a picture on its own beside text.
function Div(div)
  if div.classes:includes('column') then
    if div.content[1] and is_spacer(div.content[1]) then div.classes:insert('align-self-center') end
    div.content = Blocks(div.content)
  elseif div.classes:includes('columns') then
    local picture, text, code
    for _, column in ipairs(div.content) do
      local found = contents(column)
      code = code or found.code
      text = text or not found.picture
      picture = picture or found.picture and #column.content == 1
    end
    if picture and text and not code then div.classes:insert('align-items-center') end
  end
  return div
end

-- For readers who use a keyboard or a screen reader: hidden answers open from
-- the keyboard, anything that scrolls can be scrolled from it, and a table's
-- blank corner isn't read out as a heading.
local script = [[<script>
// Quarto floats its light/dark button at the top right if the sidebar, which a
// phone hides, has none.
document.querySelector('#quarto-sidebar .quarto-color-scheme-toggle')?.remove();
// A phone has a header to put it in, beside the search.
document.addEventListener('DOMContentLoaded', () => {
  const toggle = document.querySelector('.quarto-color-scheme-toggle.top-right');
  const header = document.querySelector('.quarto-secondary-nav .container-fluid');
  if (!toggle || !header) return;
  const phone = matchMedia('(max-width: 991.98px)');
  const button = toggle.closest('.quarto-color-scheme-toggle-container') ?? toggle;
  const place = () => (phone.matches ? header : document.body).append(button);
  phone.addEventListener('change', place);
  place();
});
// A lecture can have hundreds of formulas. Quarto draws them all before the page shows,
// so keep those far down until the first screen is finished. They stay in order, as a
// formula can define a macro for later ones.
window.addEventListener('DOMContentLoaded', () => {
  const maths = [...document.querySelectorAll('.math')];
  const first = maths.findIndex(el => el.getBoundingClientRect().top > 2 * innerHeight);
  if (!window.katex || location.hash || first < 0) return;
  const far = new Set(maths.slice(first)), waiting = [], render = katex.render;
  katex.render = (...formula) => far.has(formula[1]) ? waiting.push(formula) : render(...formula);
  const finish = () => {
    far.clear();
    for (const formula of waiting.splice(0)) katex.render(...formula);
  };
  for (const event of ['load', 'scroll', 'beforeprint']) window.addEventListener(event, finish, { capture: true, once: true });
  requestAnimationFrame(() => document.fonts.ready.then(() => setTimeout(finish)));
}, true);
// Fetch another page of the site once the pointer rests on its link, so that it opens sooner.
let resting;
document.addEventListener('pointerover', event => {
  clearTimeout(resting);
  const link = event.target.closest('a[href]');
  if (event.pointerType === 'touch' || link?.origin !== location.origin ||
      link.pathname === location.pathname || !/(\/|\.html)$/.test(link.pathname)) return;
  resting = setTimeout(() => fetch(link.href).catch(() => {}), 65);
});
// Once the page has loaded, load the pictures further down one at a time, so that they
// are ready before they are scrolled to. One scrolled to sooner still loads straight away.
window.addEventListener('load', async () => {
  for (const img of document.querySelectorAll('img[loading="lazy"]')) {
    img.loading = 'eager';
    if (!img.complete) await new Promise(resolve => img.onload = img.onerror = resolve);
  }
});
// Safari and Firefox print without the pictures that haven't loaded yet.
// Loading them on beforeprint is too late: Chrome prints without them, and Safari's
// pages can come out blank.
window.addEventListener('keydown', async event => {
  if (event.key !== 'p' || !(event.metaKey || event.ctrlKey)) return;
  event.preventDefault();
  await Promise.all([...document.images].map(img => {
    img.loading = 'eager';
    return img.decode().catch(() => {});
  }));
  window.print();
});
window.addEventListener('load', async () => {
  const all = selector => document.querySelectorAll('main ' + selector);
  for (const header of all('.callout-header[data-bs-toggle]')) {
    header.setAttribute('role', 'button');
    header.tabIndex = 0;
    header.addEventListener('keydown', event => {
      if (event.key !== 'Enter' && event.key !== ' ') return;
      event.preventDefault();
      header.click();
    });
  }
  // Laying out the last formulas asks for their fonts, and they are too wide until then.
  document.body.getBoundingClientRect();
  await document.fonts.ready;
  for (const el of all(':is(.cell-output, .sourceCode, pre, table, p, .katex-display)')) {
    const scrolls = (size, room, overflow) => size > room + 1 && /auto|scroll/.test(overflow);
    const style = getComputedStyle(el);
    if (scrolls(el.scrollWidth, el.clientWidth, style.overflowX) ||
        scrolls(el.scrollHeight, el.clientHeight, style.overflowY)) el.tabIndex = 0;
  }
  for (const th of all('th')) if (!th.textContent.trim()) th.setAttribute('role', 'cell');
});
</script>]]

-- A picture or embed with no description is named after its caption or section.
function Pandoc(doc)
  local title = pandoc.utils.stringify(doc.meta.title or '')
  local function raw(el)
    if el.text:match('<iframe') and not el.text:match('title="[^"]') then
      local name = title:gsub('["&<>%%]', '')
      el.text = el.text:gsub(' title=""', ''):gsub(' title>', '>')
        :gsub('<iframe', '<iframe title="' .. name .. '"')
      return el
    end
  end
  doc.blocks = doc.blocks:walk({
    traverse = 'topdown',
    Header = function(header) title = pandoc.utils.stringify(header) end,
    Image = function(image)
      if not image.attributes.alt then
        image.attributes.alt = #image.caption > 0 and pandoc.utils.stringify(image.caption) or title
        return image
      end
    end,
    RawInline = raw,
    RawBlock = raw,
  })
  quarto.doc.include_text('after-body', script)
  return doc
end
