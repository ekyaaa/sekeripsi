import os

paper_folder_map = {
    "01-kaplan-2025-scrapus": "13 - Kaplan et al. (2025) - AI-Based Business Lead Generation - Scrapus.pdf",
    "03-abass-2021-human-ai": "02 - Abass et al. (2021) - Human-AI Collaboration Framework.pdf",
    "04-lee-2024-developing": "18 - Lee et al. (2024) - Developing Personalized Marketing Service Using GenAI.pdf",
    "05-salminen-2022-detecting": "25 - Salminen et al. (2022) - Detecting Pain Points from Social Media Using ML.pdf",
    "06-kilroy-2022-using": "16 - Kilroy et al. (2022) - Using ML to Improve Lead Times in Emerging Needs.pdf",
    "07-kilroy-2024-prediction": "17 - Kilroy et al. (2024) - Prediction of Future Customer Needs Across Categories.pdf",
    "12-wang-2025-customer": "30 - Wang (2025) - Customer Segmentation Using Q-Learning and K-Means.pdf",
    "13-suh-2025-discovering": "28 - Suh (2025) - Discovering Customer Segments Through Interaction Behaviors.pdf",
    "15-kedi-2024-ai": "15 - Kedi et al. (2024) - AI Software for Personalized Marketing Automation.pdf",
    "16-anozie-2024-advancements": "03 - Anozie et al. (2024) - AI for Omnichannel Marketing.pdf",
    "17-ugbaja-2023-revolutionizing": "29 - Ugbaja et al. (2023) - Revolutionizing Sales Strategies Through AI Insights.pdf",
    "19-proactive-2024-proactive": "01 - Proactive Customer Support (2024).pdf"
}

for folder, pdf_name in paper_folder_map.items():
    src = os.path.abspath(os.path.join('articles/pdf', pdf_name))
    dst = os.path.abspath(os.path.join('research/papers', folder, 'paper.pdf'))
    if os.path.exists(src):
        if os.path.exists(dst):
            os.remove(dst)
        os.symlink(src, dst)
        print(f"Linked {pdf_name} -> research/papers/{folder}/paper.pdf")
