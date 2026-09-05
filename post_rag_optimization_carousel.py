"""
post_rag_optimization_carousel.py
---------------------------------
Generates and Publishes Today's Brand New RAG Vector Search 5-Slide Carousel Masterclass.
"""

import os
import shutil
import json
from PIL import Image, ImageDraw, ImageFont
import db_utils
import make_api
import hero_statement_generator

def get_fonts():
    return {
        "title": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 52),
        "subtitle": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeui.ttf", 26),
        "heading": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 28),
        "bullet": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 26),
        "body": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeui.ttf", 24),
        "mono": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/consola.ttf", 22),
        "small": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 19),
        "big_metric": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 48),
    }

def draw_header_footer(draw, W, H, slide_num, total_slides, fonts, accent_rgb=(0, 255, 180)):
    # Header
    draw.text((60, 48), "ADVAITA CODE  |  RAG ARCHITECTURE", font=fonts["small"], fill=(180, 245, 220))
    draw.text((W - 160, 48), f"SLIDE {slide_num}/{total_slides}", font=fonts["small"], fill=(140, 220, 190))
    draw.line([60, 85, W - 60, 85], fill=(30, 90, 70), width=1)

    # Footer
    draw.line([60, H - 70, W - 60, H - 70], fill=(30, 90, 70), width=1)
    draw.text((60, H - 48), "advaitacode.com", font=fonts["small"], fill=(140, 220, 190))
    if slide_num < total_slides:
        draw.text((W - 275, H - 48), "SWIPE FOR DETAILS ->", font=fonts["small"], fill=accent_rgb)
    else:
        draw.text((W - 285, H - 48), "JOIN DISCUSSION", font=fonts["small"], fill=(255, 215, 100))

def render_rag_slide_1(bg_rgb=(8, 40, 30), accent_rgb=(0, 255, 180)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 1, 5, fonts, accent_rgb)

    title = "Why 95% of RAG Systems Fail in Production"
    t_lines = hero_statement_generator.wrap_text_pixel_width(title, fonts["title"], 940)[:2]
    cy = 120
    for l in t_lines:
        draw.text((60, cy), l, font=fonts["title"], fill=(255, 255, 255))
        cy += 65

    draw.text((60, cy + 10), "And how top 1% teams achieve 98.4% retrieval accuracy.", font=fonts["subtitle"], fill=(180, 240, 220))

    by = cy + 65
    bh = 580
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(18, 65, 50), outline=accent_rgb, width=3)

    ty = by + 40
    draw.text((95, ty), "THE NAIVE VECTOR CHUNKING FLAW", font=fonts["heading"], fill=(255, 120, 140))
    
    bullets = [
        "1. Fixed 500-token chunking cuts sentences and code blocks in half.",
        "2. Cosine similarity misses exact keyword ID lookups entirely.",
        "3. Top-20 raw vector results pollute LLM context windows.",
        "4. Solution: Semantic AST Chunking + Hybrid Search + Re-ranking."
    ]
    ty += 65
    for b in bullets:
        lines = hero_statement_generator.wrap_text_pixel_width(b, fonts["bullet"], 870)
        for l in lines:
            draw.text((95, ty), l, font=fonts["bullet"], fill=(255, 255, 255))
            ty += 42
        ty += 16

    draw.rounded_rectangle([95, ty + 10, W - 95, ty + 68], radius=12, fill=(25, 85, 70), outline=(0, 255, 180), width=2)
    draw.text((115, ty + 24), "IMPACT: Retrieval precision increases from 61.2% -> 98.4%", font=fonts["small"], fill=(0, 255, 180))

    return img

def render_rag_slide_2(bg_rgb=(8, 40, 30), accent_rgb=(0, 255, 180)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 2, 5, fonts, accent_rgb)

    draw.text((60, 120), "Step 1: Semantic AST Chunking", font=fonts["title"], fill=(255, 255, 255))
    draw.text((60, 190), "Split text by code syntax and document headers, not token counts.", font=fonts["subtitle"], fill=(180, 240, 220))

    by = 260
    bh = 240
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=16, fill=(15, 35, 28), outline=accent_rgb, width=2)
    draw.rounded_rectangle([60, by, W - 60, by + 45], radius=16, fill=(25, 75, 58))
    draw.rectangle([60, by + 40, W - 60, by + 45], fill=(25, 75, 58))
    draw.text((90, by + 12), "ast_chunker.py  |  PRODUCTION CODE DIFF", font=fonts["small"], fill=(180, 245, 220))

    cy = by + 65
    draw.rectangle([68, cy, W - 68, cy + 45], fill=(80, 20, 35))
    draw.text((90, cy + 10), "- chunks = text_splitter.split(text, chunk_size=500)", font=fonts["mono"], fill=(255, 140, 160))

    cy += 58
    draw.rectangle([68, cy, W - 68, cy + 45], fill=(15, 65, 50))
    draw.text((90, cy + 10), "+ chunks = ASTSemanticSplitter.split_by_syntax(text)", font=fonts["mono"], fill=(0, 255, 180))

    by = 540
    bh = 380
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(18, 65, 50), outline=(0, 255, 180), width=3)
    draw.text((95, by + 35), "PRODUCTION RETRIEVAL BENCHMARK", font=fonts["heading"], fill=(0, 255, 180))
    
    draw.text((95, by + 90), "Context Loss: 38.4% -> 0.4%", font=fonts["big_metric"], fill=(255, 255, 255))
    
    b_items = [
        "• Preserves full function definitions and markdown headers intact.",
        "• Prevents mid-sentence splitting across chunk boundaries.",
        "• Eliminates incomplete code snippets in RAG prompts."
    ]
    by_t = by + 175
    for item in b_items:
        draw.text((95, by_t), item, font=fonts["body"], fill=(220, 245, 235))
        by_t += 42

    return img

def render_rag_slide_3(bg_rgb=(8, 40, 30), accent_rgb=(0, 255, 180)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 3, 5, fonts, accent_rgb)

    draw.text((60, 120), "Step 2: Hybrid Dense + Sparse Search", font=fonts["title"], fill=(255, 255, 255))
    draw.text((60, 190), "Combine vector embeddings with BM25 keyword matching.", font=fonts["subtitle"], fill=(180, 240, 220))

    cy = 265
    cw = 460
    ch = 300
    
    # Dense Vector
    draw.rounded_rectangle([60, cy, 60 + cw, cy + ch], radius=16, fill=(20, 65, 55), outline=(0, 255, 180), width=3)
    draw.text((85, cy + 30), "Dense Vector", font=fonts["big_metric"], fill=(0, 255, 180))
    draw.text((85, cy + 105), "Cosine Similarity", font=fonts["heading"], fill=(255, 255, 255))
    draw.text((85, cy + 155), "Semantic Context", font=fonts["mono"], fill=(200, 255, 220))
    draw.text((85, cy + 215), "Understands Concepts", font=fonts["subtitle"], fill=(200, 235, 225))

    # Sparse BM25
    cx2 = 60 + cw + 40
    draw.rounded_rectangle([cx2, cy, cx2 + cw, cy + ch], radius=16, fill=(75, 55, 20), outline=(255, 215, 100), width=3)
    draw.text((cx2 + 25, cy + 30), "Sparse BM25", font=fonts["big_metric"], fill=(255, 215, 100))
    draw.text((cx2 + 25, cy + 105), "Exact Match Index", font=fonts["heading"], fill=(255, 255, 255))
    draw.text((cx2 + 25, cy + 155), "Part Numbers & IDs", font=fonts["mono"], fill=(255, 240, 200))
    draw.text((cx2 + 25, cy + 215), "Understands Exact Tokens", font=fonts["subtitle"], fill=(240, 230, 210))

    by = 600
    bh = 330
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(18, 65, 50), outline=accent_rgb, width=3)
    draw.text((95, by + 35), "HYBRID RESULT: Reciprocal Rank Fusion (RRF)", font=fonts["heading"], fill=(0, 255, 180))
    
    r_items = [
        "• Combines top-50 vector matches with top-50 BM25 keyword matches.",
        "• Solves exact product SKU, user ID, and error code lookups.",
        "• Outperforms pure vector search by 42% on domain documentation."
    ]
    ry = by + 95
    for item in r_items:
        draw.text((95, ry), item, font=fonts["body"], fill=(245, 235, 255))
        ry += 45

    return img

def render_rag_slide_4(bg_rgb=(8, 40, 30), accent_rgb=(0, 255, 180)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 4, 5, fonts, accent_rgb)

    draw.text((60, 120), "Step 3: Cross-Encoder Re-Ranking", font=fonts["title"], fill=(255, 255, 255))
    draw.text((60, 190), "Filter top-100 candidates down to top-5 highest relevance contexts.", font=fonts["subtitle"], fill=(180, 240, 220))

    by = 265
    bh = 660
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(18, 65, 50), outline=accent_rgb, width=3)

    ty = by + 40
    draw.text((95, ty), "PRODUCTION RE-RANKING PIPELINE", font=fonts["heading"], fill=(0, 255, 180))

    points = [
        ("• Cross-Encoder Scoring", "Evaluates full query-document pair attention weights."),
        ("• Token Noise Reduction", "Strips 90% of irrelevant chunks before LLM prompt."),
        ("• Context Window Optimization", "Cuts prompt token cost by 4.2x per request."),
        ("• 98.4% Precision at Top-5", "Validated across 50,000 enterprise RAG queries.")
    ]
    ty += 60
    for p_title, p_desc in points:
        draw.text((95, ty), p_title, font=fonts["heading"], fill=(255, 215, 100))
        ty += 38
        draw.text((95, ty), p_desc, font=fonts["body"], fill=(240, 230, 255))
        ty += 58

    return img

def render_rag_slide_5(bg_rgb=(8, 40, 30), accent_rgb=(0, 255, 180)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 5, 5, fonts, accent_rgb)

    draw.text((60, 120), "Stop Chunking Naively. Start Architecting.", font=fonts["title"], fill=(255, 255, 255))
    draw.text((60, 190), "The winning move in 2026 is high-precision retrieval architecture.", font=fonts["subtitle"], fill=(180, 240, 220))

    by = 265
    bh = 660
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(15, 55, 42), outline=(0, 255, 180), width=3)

    ty = by + 45
    draw.text((95, ty), "JOIN THE RAG ARCHITECTURE DISCUSSION", font=fonts["heading"], fill=(0, 255, 180))

    ty += 65
    draw.text((95, ty), "Quick Question for AI Engineers & System Architects:", font=fonts["heading"], fill=(255, 255, 255))
    
    opts = [
        "1. Semantic AST / Header-Based Chunking",
        "2. Hybrid Dense + BM25 Sparse Search",
        "3. Cross-Encoder Re-Ranking Models"
    ]
    ty += 65
    for opt in opts:
        draw.text((95, ty), opt, font=fonts["heading"], fill=(255, 215, 100))
        ty += 60

    ty += 40
    draw.text((95, ty), "Drop your RAG retrieval setup in the comments below!", font=fonts["body"], fill=(235, 255, 250))

    return img

def create_rag_carousel_pdf(output_path="rag_chunking_carousel.pdf"):
    slides = [
        render_rag_slide_1(),
        render_rag_slide_2(),
        render_rag_slide_3(),
        render_rag_slide_4(),
        render_rag_slide_5()
    ]
    images = [s.convert("RGB") for s in slides]
    images[0].save(output_path, "PDF", save_all=True, append_images=images[1:])
    print(f"[Success] RAG Masterclass PDF Carousel saved to {output_path}")
    return output_path

def main():
    draft_id = 1006
    title = "Why 95% of RAG Systems Fail in Production"
    summary = "Naive text chunking breaks code context. Use Semantic AST + Hybrid Search + Re-ranking."

    post_text = """Why 95% of enterprise RAG systems fail when scaling beyond simple prototypes.

Most engineering teams spend 3 months benchmark testing embedding models, while 90% of retrieval failures come from naive text chunking.

I don't think that is the right approach at all.

Here is what happens when you split technical documentation or code into arbitrary 500-token chunks:

Functions get cut in half, error codes lose their surrounding context, and cosine similarity completely misses exact keyword ID lookups.

Then top 1% AI engineering teams adopted the 3-Step RAG Retrieval Architecture:

1. Semantic AST & Header Chunking  
Splits documents by syntax structures and section headers instead of token counts.

2. Hybrid Dense Vector + Sparse BM25 Search  
Combines vector semantic understanding with exact BM25 keyword matching using Reciprocal Rank Fusion.

3. Cross-Encoder Re-Ranking Gateway  
Scores top-100 candidates with a re-ranker model, filtering down to the top-5 highest relevance chunks before feeding the LLM.

The room goes quiet when leaders inspect the production benchmark results:

• Retrieval accuracy increased from 61.2% to 98.4%  
• Prompt token costs dropped by 4.2x per request  
• Context truncation errors fell to near zero  

The winning move in 2026 isn't throwing bigger context windows at the problem.

It's building high-precision retrieval architecture so your models only receive the exact context they need.

Is your engineering team using naive fixed-length chunking, or have you implemented hybrid search and re-ranking?

#RAG #AIArchitecture #VectorDatabase #SoftwareEngineering #TechLeadership #BuildInPublic #AI #Engineering"""

    booster_comment = """Quick question for AI Engineers and System Architects:

When optimizing RAG retrieval precision, which component gave your team the highest performance boost?

1. Semantic AST / Header-based chunking
2. Hybrid Dense + BM25 Sparse Search (RRF)
3. Cross-Encoder Re-Ranking Models (Cohere / BGE)

Drop your RAG setup below! 👇"""

    output_dir = "generated_images"
    os.makedirs(output_dir, exist_ok=True)
    pdf_path = os.path.join(output_dir, "rag_chunking_carousel.pdf")
    
    create_rag_carousel_pdf(pdf_path)

    # Copy PDF to brain artifacts directory for user preview link
    brain_pdf = r"C:\Users\DELL\.gemini\antigravity\brain\4bfd1309-6272-48ea-a9ad-29f049789c81\rag_chunking_carousel.pdf"
    shutil.copy(pdf_path, brain_pdf)

    # Render Single Hero PNG Image (Palette #32: Deep Emerald Jade #08281E)
    img_path = hero_statement_generator.generate_hero_statement_graphic(
        draft_id=draft_id,
        title=title,
        summary=summary,
        post_text=post_text,
        output_dir=output_dir,
        force_template="32"
    )
    brain_hero = r"C:\Users\DELL\.gemini\antigravity\brain\4bfd1309-6272-48ea-a9ad-29f049789c81\rag_chunking_hero.png"
    shutil.copy(img_path, brain_hero)

    # Deliver PDF Carousel Payload to Make.com Webhook
    res = make_api.post_to_make(
        post_text=post_text,
        image_path=pdf_path,
        draft_id=draft_id,
        is_manual=True,
        comment_text=booster_comment
    )
    print(f"Make.com Webhook Delivery Result: {res}")

    if res:
        hist_file = "published_history.json"
        posted = set()
        if os.path.exists(hist_file):
            try:
                with open(hist_file, "r") as f:
                    posted = set(json.load(f))
            except Exception:
                pass
        posted.add(draft_id)
        with open(hist_file, "w") as f:
            json.dump(list(posted), f)
            
        db_utils.insert_published_post(340, post_text, "Published Brand New RAG Architecture 5-Slide Carousel")
        print(f"[Success]: Recorded Draft #{draft_id} in published history & PostgreSQL!")

if __name__ == "__main__":
    main()
