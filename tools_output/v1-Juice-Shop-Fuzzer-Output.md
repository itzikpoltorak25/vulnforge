(vulnforge) PS D:\Projects\vulnforge> .venv\Scripts\python -m modules.fuzzer --target http://127.0.0.1:3000 --wordlist modules/fuzzer/data/common.txt --rate 500  
275/4751 words (6%) 55 req/s, 5s duration
580/4751 words (12%) 57 req/s, 10s duration
875/4751 words (18%) 58 req/s, 15s duration
1085/4751 words (23%) 54 req/s, 20s duration
1295/4751 words (27%) 51 req/s, 25s duration
1545/4751 words (33%) 51 req/s, 30s duration
1820/4751 words (38%) 52 req/s, 35s duration
2090/4751 words (44%) 52 req/s, 40s duration
2380/4751 words (50%) 52 req/s, 45s duration
2655/4751 words (56%) 53 req/s, 50s duration
2925/4751 words (62%) 53 req/s, 55s duration
3250/4751 words (68%) 54 req/s, 60s duration
3510/4751 words (74%) 53 req/s, 65s duration
3780/4751 words (80%) 53 req/s, 71s duration
4070/4751 words (86%) 53 req/s, 76s duration
4335/4751 words (91%) 53 req/s, 81s duration
4600/4751 words (97%) 53 req/s, 86s duration
20 hits, 4731 filtered, 4751/4751 words, 4756 requests, stopped: exhausted
wordlist: common.txt
200 483 http://127.0.0.1:3000/.well-known/security.txt
200 2232676 http://127.0.0.1:3000/Video
500 2408 http://127.0.0.1:3000/api
500 2432 http://127.0.0.1:3000/api/experiments
500 2462 http://127.0.0.1:3000/api/experiments/configurations
500 2410 http://127.0.0.1:3000/apis
301 156 http://127.0.0.1:3000/assets
200 11329 http://127.0.0.1:3000/ftp
301 155 http://127.0.0.1:3000/media
500 1043 http://127.0.0.1:3000/profile
200 5863 http://127.0.0.1:3000/promotion
500 2531 http://127.0.0.1:3000/redirect
500 2410 http://127.0.0.1:3000/rest
500 2424 http://127.0.0.1:3000/restaurants
500 2416 http://127.0.0.1:3000/restore
500 2418 http://127.0.0.1:3000/restored
500 2422 http://127.0.0.1:3000/restricted
200 28 http://127.0.0.1:3000/robots.txt
200 483 http://127.0.0.1:3000/security.txt
200 2232676 http://127.0.0.1:3000/video
(vulnforge) PS D:\Projects\vulnforge>
