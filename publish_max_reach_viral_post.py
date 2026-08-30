"""
publish_max_reach_viral_post.py
-------------------------------
Publishes the virally-optimized masterclass post (Ramp 70k AI study + Slate Blue Hero Graphic)
directly to LinkedIn via Make.com API.
"""

import os
import db_utils
import make_api

def main():
    draft_id = 901
    img_path = "generated_images/draft_901.png"
    
    post_text = """Ramp pulled the AI spending data on 70,000 companies.

The median business spends $12 per employee per month. The top 1% spend $7,400.

That's a 600x gap — and almost everyone is misinterpreting why.

Most people read it as a money story: "The big enterprises can afford $7,400, but smaller teams can't."

I don't think that's it at all.

Here's what happens when I sit with a business owner who tells me they tried AI and "it didn't do much":

They bought a subscription. One person uses it. It writes the odd email and tidies up a draft. $12 of value, roughly.

Then I ask what process they'd hand it next:
• Quoting a complex job?
• Onboarding a new client?
• Chasing an overdue invoice?

And the room goes completely quiet.

Not because the work isn't happening. It happens every single day.

It just lives entirely inside someone's head — done a little differently each time, with no written steps, no standard input, and no documented output.

You can't hand that to anything. Not a new hire. Not an agency. Not AI.

So the $12 spend isn't a budget restriction. It's the natural ceiling of a business with nothing written down. That is literally all the automation the business can absorb.

Once a process is documented, it has an input, a workflow, and a verified result. Now there's a target. Now the spend has somewhere to go.

The companies spending $7,400 at the top of that chart didn't find better AI models.

They wrote their work down first.

You can't automate a process that only exists in someone's head.

What is one core process in your company that is still stuck entirely in someone's head?

#ProcessAutomation #AIStrategy #Operations #SystemDesign #BuildInPublic"""

    print("Publishing Max-Reach Viral Masterclass Post to LinkedIn...")
    res = make_api.post_to_make(post_text, img_path if os.path.exists(img_path) else None, draft_id=draft_id, is_manual=True)
    print(f"Make.com Response: {res}")
    
    if res:
        db_utils.insert_published_post(draft_id, post_text, "Posted max reach viral post")
        print("Successfully recorded post in PostgreSQL published_posts!")

if __name__ == "__main__":
    main()
