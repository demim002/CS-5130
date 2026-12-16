from huggingface_hub import scan_cache_dir




'''
the local LLM model 'Qwen/Qwen3-1.7B' requires around 4GB RAM, this is to delete the local LLM
'''
cache_info = scan_cache_dir()

for repo in cache_info.repos:
    if repo.repo_id == "Qwen/Qwen3-1.7B":
        print("Found:", repo.repo_id)
        print("Size:", repo.size_on_disk / (1024 ** 3), "GB")

        strategy = cache_info.delete_revisions(
            *[revision.commit_hash for revision in repo.revisions]
        )

        strategy.execute()

        print("Qwen3-1.7B deleted.")