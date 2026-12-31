-- An SVG says its size in its first tag. If it only says its shape, it fills the
-- page unless it is given a width.
local function svg_size(svg, has_width)
  local tag = svg:match('<svg%s.->')
  local function length(name)
    local number, unit = tag:match('%s' .. name .. '="([%d.]+)(%a*)"')
    local scale = ({ [''] = 1, px = 1, pt = 4 / 3 })[unit]
    return scale and tonumber(number) * scale
  end
  local width, height = length('width'), length('height')
  if not (width and height) and has_width then
    width, height = tag:match('viewBox="%S+ %S+ (%S+) (%S+)"')
  end
  return width and height and { width = width, height = height }
end

-- The size a browser will give a picture. Pandoc gets it wrong for SVG and WebP.
local function natural_size(src, has_width)
  if src:match('^%a+:') then return end
  local ok, size = pcall(function()
    local _, data = pandoc.mediabag.fetch(src)
    local format = pandoc.image.format(data)
    if format == 'svg' then return svg_size(data, has_width) end
    return (format == 'png' or format == 'jpeg' or format == 'gif') and pandoc.image.size(data)
  end)
  return ok and size or nil
end

-- A picture far down loads after the page, or when it is scrolled near. The page is
-- told its size, so that its space is kept and nothing moves; one whose size isn't known
-- loads with the page.
function Image(image)
  local attributes = image.attributes
  if not (attributes.width and attributes.height) then
    local size = natural_size(image.src, attributes.width)
    if not size then return end
    attributes.style = ('contain-intrinsic-size:%spx %spx;aspect-ratio:auto %s/%s;%s'):format(
      size.width, size.height, size.width, size.height, attributes.style or '')
  end
  attributes.loading = 'lazy'
  return image
end
