-- Ends a reveal deck with the plugin's scripts, given its `annotate` and
-- `multiplex-relay` options. They are written into the page because Quarto 2
-- ignores `revealjs-plugins`, and 2.0.55 copies an HTML dependency beside a
-- deck without loading it.

-- Order matters: annotate.js returns immediately if `window.perfectFreehand` is
-- not already there, and the geometry/model/pdf modules are what it draws and
-- exports with.
local SCRIPTS = {
  'palm-rejection.js', 'perfect-freehand.min.js', 'annotate-geometry.js',
  'annotate-model.js', 'annotate-codec.js', 'annotate-pdf.js', 'annotate.js',
  'annotate-pages.js', 'socket.io.min.js', 'multiplex.js'
}

local function plain(value)
  local kind = pandoc.utils.type(value)
  if kind == 'Inlines' or kind == 'Blocks' then value = pandoc.utils.stringify(value) end
  if type(value) ~= 'table' then return tonumber(value) or value end
  local out = {}
  for key, item in pairs(value) do out[key] = plain(item) end
  return out
end

function Meta(meta)
  if not quarto.doc.is_format('revealjs') then return end
  local html = {}
  local options = plain(meta.annotate or {})
  local extension = assert(io.open(quarto.utils.resolve_path('_extension.yml')))
  options.version = extension:read('a'):match('version: (%S+)')
  extension:close()
  local function script(text) html[#html + 1] = '<script>\n' .. text .. '\n</script>' end
  script('Reveal.configure(' .. quarto.json.encode({
    annotate = options,
    multiplexRelay = plain(meta['multiplex-relay'] or {})
  }) .. ');')
  for _, name in ipairs(SCRIPTS) do
    local file = assert(io.open(quarto.utils.resolve_path(name)))
    script(file:read('a'))
    file:close()
  end
  script('Reveal.registerPlugin(RevealMultiplex);')
  quarto.doc.include_text('after-body', table.concat(html, '\n'))
end
