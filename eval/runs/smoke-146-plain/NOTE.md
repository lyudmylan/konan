# A smoke run, not a result

The runs of this folder are a test of the mechanism of a method comparison (#146): each side runs from its
prompt to a journal that the scorer reads. They ran on `claude-haiku-5-5`, two fixtures, one repetition, at
commit 79b2c0a. They are no part of a comparison, and they say nothing on which side is better.

At that commit the working copy of the konan side still held the product document and the onboarding skill,
which a later commit of the same change request took out. The scorecard of this folder is the one the runner
wrote; a wrong verdict in it is a wrong verdict of that run of the small model.
