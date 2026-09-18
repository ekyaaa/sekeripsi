import os
import json
import shutil

rename_map = {
    "01 - Proactive Customer Support Re-Architecting A Customer Suppor.pdf": "01 - Proactive Customer Support (2024).pdf",
    "02 - A Human-AI Collaboration Framework for Building High-Convers.pdf": "02 - Abass et al. (2021) - Human-AI Collaboration Framework.pdf",
    "03 - Advancements in artificial intelligence for omnichannel mark.pdf": "03 - Anozie et al. (2024) - AI for Omnichannel Marketing.pdf",
    "10 - Business (mis)Use Cases of Generative AI.pdf": "10 - Houde et al. (2020) - Business (mis)Use Cases of Generative AI.pdf",
    "12 - Data-Driven Transformation of Technical Pre-Sales Engineerin.pdf": "12 - Joshi (2025) - Transformation of Technical Pre-Sales Engineering.pdf",
    "13 - A review of AI-based business lead generation Scrapus as a c.pdf": "13 - Kaplan et al. (2025) - AI-Based Business Lead Generation - Scrapus.pdf",
    "15 - AI software for personalized marketing automation in SMEs En.pdf": "15 - Kedi et al. (2024) - AI Software for Personalized Marketing Automation.pdf",
    "16 - Using Machine Learning to Improve Lead Times in the Identifi.pdf": "16 - Kilroy et al. (2022) - Using ML to Improve Lead Times in Emerging Needs.pdf",
    "17 - Prediction of future customer needs using machine learning a.pdf": "17 - Kilroy et al. (2024) - Prediction of Future Customer Needs Across Categories.pdf",
    "18 - Developing Personalized Marketing Service Using Generative A.pdf": "18 - Lee et al. (2024) - Developing Personalized Marketing Service Using GenAI.pdf",
    "20 - Collaborative intelligence How human and artificial intellig.pdf": "20 - Paschen et al. (2020) - Collaborative Intelligence in B2B Sales Funnel.pdf",
    "23 - Business Lead Generation for Online Real Estate Services A C.pdf": "23 - Rahman et al. (2012) - Business Lead Generation for Real Estate Services.pdf",
    "24 - Case Study of Skilful Use of LLM-Based Generative AI in Mana.pdf": "24 - Ravimohan & Sahasrabudhe (2024) - Generative AI in Business Management.pdf",
    "25 - Detecting Pain Points from User-Generated Social Media Posts.pdf": "25 - Salminen et al. (2022) - Detecting Pain Points from Social Media Using ML.pdf",
    "28 - Discovering customer segments through interaction behaviors.pdf": "28 - Suh (2025) - Discovering Customer Segments Through Interaction Behaviors.pdf",
    "29 - Revolutionizing Sales Strategies through AI-Driven Customer.pdf": "29 - Ugbaja et al. (2023) - Revolutionizing Sales Strategies Through AI Insights.pdf",
    "30 - Customer segmentation in the digital marketing using a Q-lea.pdf": "30 - Wang (2025) - Customer Segmentation Using Q-Learning and K-Means.pdf"
}

for old_name, new_name in rename_map.items():
    old_p = os.path.join('articles/pdf', old_name)
    new_p = os.path.join('articles/pdf', new_name)
    if os.path.exists(old_p):
        os.rename(old_p, new_p)
        print(f"Renamed: {old_name} -> {new_name}")

print("Done renaming!")
