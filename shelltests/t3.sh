
mkdir -p ./output3/zzz
mkdir -p ./output3/aaa
mkdir -p ./output3/bbb
mkdir -p ./output3/ccc
mkdir -p ./output3/ddd
mkdir -p ./output3/eee
mkdir -p ./output3/fff

pip install paddlepaddle-gpu==3.2.1 -i https://www.paddlepaddle.org.cn/packages/stable/cu126/


# Run PP-OCRv5 inference
echo "ZZZ==========="
paddleocr ocr -i https://ap4.www.vanportdev.com/aab.jpeg --use_doc_orientation_classify False --use_doc_unwarping False --use_textline_orientation False   \
--save_path ./output3/zzz

# Run PP-StructureV3 inference
echo "AAA==========="
paddleocr pp_structurev3 -i https://ap4.www.vanportdev.com/aab.jpeg --use_doc_orientation_classify False --use_doc_unwarping False \
--save_path ./output3/aaa

echo "BBB==========="
paddleocr pp_structurev3 -i https://ap4.www.vanportdev.com/aab.jpeg --use_doc_orientation_classify False --use_doc_unwarping True \
--save_path ./output3/bbb

echo "CCC==========="
paddleocr pp_structurev3 -i https://ap4.www.vanportdev.com/aab.jpeg --use_doc_orientation_classify True --use_doc_unwarping False \
--save_path ./output3/ccc

echo "DDD==========="
paddleocr pp_structurev3 -i https://ap4.www.vanportdev.com/aab.jpeg --use_doc_orientation_classify True --use_doc_unwarping True \
--save_path ./output3/ddd


# Get the Qianfan API Key at first, and then run PP-ChatOCRv4 inference
echo "EEE==========="
paddleocr pp_chatocrv4_doc -i https://paddle-model-ecology.bj.bcebos.com/paddlex/imgs/demo_image/vehicle_certificate-1.png -k 驾驶室准乘人数 --qianfan_api_key your_api_key --use_doc_orientation_classify False --use_doc_unwarping False  \
--save_path ./output3/eee


# Run PaddleOCR-VL inference
echo "FFF============"
pip install safetensors==0.7.0rc0
paddleocr doc_parser -i https://ap4.www.vanportdev.com/aab.jpeg \
--save_path ./output3/fff


echo "VVV============"
# Get more information about "paddleocr ocr"
paddleocr ocr --help


