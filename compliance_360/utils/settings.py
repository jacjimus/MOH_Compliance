import re


def regex_search(items: list[dict[any]], query: str, query_fields: list[str]):
	# Convert query into keywords for regex
	words = query.split()
	pattern = "|".join(map(re.escape, words))

	regex = re.compile(pattern, re.IGNORECASE)

	results = []
	for item in items:
		combined_text = "".join(
			[f"{item.get(field, '')}" for field in query_fields]
		)  # f"{item.get('license_name', '')}{item.get('description', '')}"

		if regex.search(combined_text):
			results.append(item)

	return results
