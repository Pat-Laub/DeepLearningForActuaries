-- The size a browser will give a picture. Pandoc gets it wrong for SVG and WebP.
local function natural_size(src)
  if src:match('^%a+:') then return end
  local ok, size = pcall(function()
    local _, data = pandoc.mediabag.fetch(src)
    local format = pandoc.image.format(data)
    return (format == 'png' or format == 'jpeg' or format == 'gif') and pandoc.image.size(data)
  end)
  return ok and size or nil
end

-- A picture loads when it is scrolled near. The page is told its size, so that its
-- space is kept and nothing moves; one whose size isn't known loads with the page.
function Image(image)
  local attributes = image.attributes
  if not (attributes.width and attributes.height) then
    local size = natural_size(image.src)
    if not size then return end
    attributes.style = ('contain-intrinsic-size:%dpx %dpx;aspect-ratio:auto %d/%d;%s'):format(
      size.width, size.height, size.width, size.height, attributes.style or '')
  end
  attributes.loading = 'lazy'
  return image
end
