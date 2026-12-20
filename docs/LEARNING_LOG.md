Day 01:

what I learned: 
1. we are using two models for two different reasons. OpenAI for embedding and claude for Chat model. if I use two different models, since they serve 2 different purposes, it's perfectly fine. The reason for chosing OpenAI for embedding is that it is a inexpensive embedding focussed model (text-embedding-3-small). However, if I change the embedding model, I have to re-ingest the data because vectors from different models cannot compare with each other.

what broke:


what I decided and why:

