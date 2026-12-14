#! /usr/bin/env python3

import github
import os
import sys
import time

RETRIES = 10

g = github.Github(os.environ["GITHUB_TOKEN"])
tag_name = os.environ["GITHUB_TAG"]
tag_prefix = "refs/tags/"
if tag_name.startswith(tag_prefix):
    tag_name = tag_name[len(tag_prefix) :]
assert len(sys.argv) == 2
asset_path = sys.argv[1]
asset_name = os.path.basename(asset_path)

repo = g.get_repo(os.environ["GITHUB_REPOSITORY"])

tags = list(repo.get_tags())

for tag in tags:
    if tag.name == tag_name:
        break
else:
    raise RuntimeError("no tag named " + repr(tag_name))

try:
    print("Creating GitHub release for tag " + repr(tag_name) + "...")
    repo.create_git_release(tag_name, tag_name, tag.commit.commit.message)
except github.GithubException as github_error:
    errors = github_error.data.get("errors", []) if isinstance(github_error.data, dict) else []
    if any(error.get("code") == "already_exists" for error in errors):
        print("Release for tag " + repr(tag_name) + " already exists; using the existing release.")
    else:
        raise


def get_release():
    for i in range(RETRIES):
        releases = list(repo.get_releases())
        for release in releases:
            if release.tag_name == tag_name:
                return release
        print(f"Release for tag {repr(tag_name)} not found. Retrying...")
        time.sleep(1)
    raise RuntimeError("no release for tag " + repr(tag_name))


release = get_release()

existing_assets = [asset for asset in release.get_assets() if asset.name == asset_name]
if existing_assets:
    raise RuntimeError(
        "asset already exists; refusing to delete or overwrite an existing release asset: "
        + repr(asset_name)
    )

print("Uploading " + repr(asset_path) + "...")
for attempt in range(RETRIES):
    try:
        print("Upload attempt #{} of {}...".format(attempt + 1, RETRIES))
        release.upload_asset(asset_path)
        break
    except github.GithubException:
        if attempt + 1 == RETRIES:
            raise
        time.sleep(1)
else:
    raise RuntimeError("All upload attempts failed.")

print("RELEASE_ASSET_UPLOADED=" + asset_name)
