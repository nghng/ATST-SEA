cd ../../../downstream
gpu_id='1'
arch="frameatst"
lr_scale=1.0
bsz=25
max_epochs=40
lr="1e-1"
test_ckpt="/home/hungle/Workspace/SpeakerAnonymization/audiossl/model/atst_ft_StrongAS_eps28.ckpt"
echo test: ${arch}, learning rate: ${lr}, lr_scale: ${lr_scale}

python3 train_as_strong.py --nproc ${gpu_id} --learning_rate ${lr} --arch ${arch} \
    --pretrained_ckpt_path "/home/hungle/Workspace/SpeakerAnonymization/audiossl/model/atst_ft_StrongAS_eps28.ckpt" \
    --dcase_conf "./utils_as_strong/conf/frame_40_nac_enhanced.yaml" \
    --dataset_name "as_strong" \
    --save_path "/home/hungle/Workspace/Datasets/AudioSet/extracted_f_huggingface/exp/audiossl/nac_enhanced_with_pen/" \
    --batch_size_per_gpu ${bsz} \
    --prefix "_frame_atst" \
    --lr_scale ${lr_scale} \
    --max_epochs ${max_epochs} \
    --test_from_checkpoint ${test_ckpt}
