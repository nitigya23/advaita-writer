import re

text = "We saved $439,000 and 40 hours of work, representing an 80% improvement and $1B in pipeline."
pattern = r"(\$\d+(?:,\d{3})*(?:\.\d+)?(?:[KMBkmb])?|\d+(?:\.\d+)?%|\d+(?:,\d{3})*(?:\.\d+)?\s*(?:million|billion|thousand|hours|days|x|X))"
print(re.findall(pattern, text))
