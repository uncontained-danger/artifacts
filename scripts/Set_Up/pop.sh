#!/bin/bash
file_path=$1

for((i = 1; i <= 100; i++)); do
	while IFS= read -r line; do
		query="https://hub.docker.com/v2/search/repositories/?query=$line&page=$i&page_size=100"
		response=$(curl -sS "$query" | jq '.results[] | .repo_name')
		echo "$response"
		sleep 0.3
	done < "$file_path"
done
