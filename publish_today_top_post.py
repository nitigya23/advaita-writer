"""
publish_today_top_post.py
-------------------------
Publishes today's top approved draft (#341: Meta's Open AI vs Closed APIs) 
with its LinkedIn Hero-Statement Graphic directly to LinkedIn via Make.com API.
"""

import os
import db_utils
import make_api

def main():
    draft_id = 341
    img_path = "generated_images/draft_341.png"
    
    post_text = """Zuckerberg is telling you AI should be "for everyone" — but the fine print is where your business strategy actually lives.

Meta's Glimmer release gives you a truly open-weight model you can download, self-host, and fine-tune on your own infrastructure. Muse Spark, meanwhile, stays locked behind APIs. This isn't a philosophical squabble over ideology — it's a fork in the road for how your company will handle data sovereignty, customization depth, and long-term cost structure.

For SMEs, the choice is brutally practical. Open-weight models like Glimmer let you keep sensitive customer data on-premise, comply with strict industry regulations, and tailor the model to your niche without paying per-token forever. The trade-off? You own the infrastructure burden, the security patches, and the ML engineering talent required to actually run it well. Closed models like Muse Spark hand you convenience, automatic updates, and zero hardware overhead — but you surrender control over your data pipeline and accept vendor lock-in as a recurring line item. Every workflow you design today should be benchmarked against both realities before you commit your engineering hours.

At Advaita, we see this as a spectrum, not a binary. The winning move for most SMEs isn't picking a side — it's building an architecture that lets you switch between open-weight and API-based models as your compliance needs, budget, and team maturity evolve.

Which side of the fence does your current AI stack sit on — and have you stress-tested that decision against your next 18 months of growth?

#AI #MachineLearning #BuildInPublic #AIArchitecture #SoftwareEngineering"""

    print(f"Publishing Today's Top Approved Draft #{draft_id} to LinkedIn...")
    res = make_api.post_to_make(post_text, img_path if os.path.exists(img_path) else None, draft_id=draft_id, is_manual=True)
    print(f"Make.com Response: {res}")
    
    if res:
        db_utils.insert_published_post(draft_id, post_text, "Posted top approved post for today")
        print("Successfully recorded post in PostgreSQL published_posts!")

if __name__ == "__main__":
    main()
