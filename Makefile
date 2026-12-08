spec.pdf : spec.md images/*
	pandoc --standalone --output=spec.pdf spec.md

# Notes markpage du dossier vecteurs/ : make vecteurs/signaux-vecteurs-v1.pdf
vecteurs/%.pdf : vecteurs/%.md
	npx -y @orlarey/markpage pdf $< -o $@
