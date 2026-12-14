"""Convert spotifyql.html → spotifyql.pdf using Playwright (headless Chromium)."""

import asyncio
import os

async def main():
    from playwright.async_api import async_playwright

    here = os.path.dirname(os.path.abspath(__file__))
    html_path = os.path.join(here, "spotifyql.html")
    pdf_path = os.path.join(here, "spotifyql.pdf")

    print("Converting to PDF...")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto(f"file:///{html_path.replace(os.sep, '/')}")
        await page.pdf(
            path=pdf_path,
            format="A4",
            print_background=True,
            margin={"top": "0.5cm", "bottom": "0.5cm", "left": "0.5cm", "right": "0.5cm"},
        )
        await browser.close()

    print(f"Done! Saved to {pdf_path}")

if __name__ == "__main__":
    asyncio.run(main())
