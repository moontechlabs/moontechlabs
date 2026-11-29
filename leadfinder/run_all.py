"""Komplette Pipeline: Gruppen suchen -> Posts laden -> Leads bewerten."""
import find_groups
import score_leads
import scrape_posts

if __name__ == "__main__":
    find_groups.main()
    scrape_posts.main()
    score_leads.main()
