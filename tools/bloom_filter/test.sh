cargo run --release bff \
   --inputs /home/mufaddal/llm_training_data_prep/test \
   --output-directory  /home/mufaddal/llm_training_data_prep/test_output\
   --expected-ngram-count 20000000 \
   --fp-rate 0.01 \
   --min-ngram-size 4 \
   --max-ngram-size 55 \
   --filtering-threshold 0.8 \
   --remove-type both

