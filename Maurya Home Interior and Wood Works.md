# Maurya Home Interior and Wood Works

A responsive, self-contained static website prepared for GitHub Pages. The site uses relative asset URLs, so it works both at a repository root and at a project URL such as `https://username.github.io/repository/`.

## Publish with GitHub Pages

1. Create a GitHub repository and upload the **contents** of this project to the repository root. Keep `index.html`, `.nojekyll`, `asset-manifest.json`, the image files, and the `.github` and `scripts` folders at the top level as provided.
2. Push the files to the `main` or `master` branch.
3. In the repository, open **Settings → Pages** and choose **GitHub Actions** as the build and deployment source.
4. The included workflow generates the asset manifest and publishes the site on each push to `main` or `master`. Check the **Actions** tab for deployment status and the live URL.

## Add images or other assets

Upload image files directly to the repository root, next to `index.html`. Supported gallery formats include JPG, PNG, WebP, AVIF and GIF. After the next push and deployment, new images are added to the gallery automatically; there is no need to edit HTML or provide a folder path.

Use descriptive filenames to get useful captions and automatic gallery filters. For example, `kitchen-island.webp`, `bedroom-wardrobe.jpg` or `living-room-partition.png`. Filenames beginning with `hero-`, `logo-` or `about-` automatically replace the corresponding hero, logo or about image. Other supported files such as fonts, SVGs, PDFs, audio and video are included in the generated manifest, though they are not displayed in the photo gallery automatically.

The included starter photos are already in the root and continue to work if the manifest is unavailable. For a local preview, run `python3 -m http.server 8000` from this folder and open `http://localhost:8000`. If you add images and want to preview them before pushing, run `node scripts/generate-asset-manifest.mjs` first.

## Website behavior

The enquiry form and furniture cart send requests to WhatsApp. Online checkout is not enabled because no payment gateway is configured. Google Fonts are an optional enhancement; system fonts remain as fallbacks if the font service is unavailable.
