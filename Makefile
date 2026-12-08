spec.pdf : spec.md images/*
	pandoc --standalone --output=spec.pdf spec.md

vecteurs/signaux-vecteurs.pdf : vecteurs/signaux-vecteurs.md
	npx -y @orlarey/markpage pdf $< -o $@
