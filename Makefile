spec.pdf : spec.md images/*
	pandoc --standalone --output=spec.pdf spec.md

# the reference interpreter replays the tables, the laws and the examples of the documents
test :
	cd interpreter && python3 test_documents.py

.PHONY : test
