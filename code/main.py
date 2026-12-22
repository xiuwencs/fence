# -*- coding: utf-8 -*-
from pathlib import Path
import time
start_time = time.time()
from Import_hex import import_file
from VariableFieldExtraction import entopy_anlysis
import argparse
from LengthByteAssociationRecognition import len_cluster, cluster
from LengthByteAssociationRecognition import x_kmeans
import os
from LengthByteAssociationRecognition import find_candidate_field, find_target_byte
from LengthFieldExtraction import determine_field
from Evaluation import (
    build_fixed_ground_truth,
    build_variable_ground_truth,
    evaluate_fields,
    print_results,
)


if __name__ == '__main__':

    parser = argparse.ArgumentParser()
    parser.add_argument('-p', '--protocol', nargs='+',
                        default=['STUN'], dest='protocol_name',
                        help='protocol name')

    args = parser.parse_args()
    protocol = args.protocol_name[0]
    protocol_name = protocol.lower()

    file = Path("D:\\") / "PyCharmProjects" / "FENCE" / "dataset" / (protocol_name + ".pcapng")
    print(f"file:{file}")
    # 导入文件
    pcapng_file = os.path.normpath(file)
    trans_file = 'D:/paperdata/txtfile.txt'

    import_data = import_file(pcapng_file, trans_file, protocol_name)

    # 消息类型聚类
    # 仅包含目标协议的数

    cluster_data_k = x_kmeans(import_data)

    cluster_data_k = len_cluster(cluster_data_k)
    len_idx = []
    len_k = []
    for i in range(len(cluster_data_k)):
        idx, idx_k = find_candidate_field(cluster_data_k[i])
        len_idx.append(idx)
        len_k.extend(idx_k)

    print(f"len_idx:{len_idx}")
    print(f"len_k:{len_k}")
    print(f"len of len_k:{len(len_k)}")
    target_indices, values_k = find_target_byte(len_idx, len_k, cluster_data_k)
    if target_indices:
        print(f"target_indices:{target_indices}")
    else:
        print(f"No a specific byte!")

    print(f"values_k:{values_k}")
    cluster_data = x_kmeans(import_data)
    offset = entopy_anlysis(cluster_data,values_k)

    predictions = determine_field(cluster_data_k, offset, values_k, target_indices)
    end_time = time.time()
    print(f"运行时间为：{end_time-start_time}")

    if protocol.lower() in ("mqtt", "websocket"):

        ground_truth = build_variable_ground_truth(
            protocol,
            import_data
        )

    else:

        ground_truth = build_fixed_ground_truth(
            protocol,
            range(len(import_data))
        )

    print(f"Ground truth messages: {len(ground_truth)}")
    print(f"Predicted messages: {len(predictions)}")

    results = evaluate_fields(
        predictions,
        ground_truth
    )

    print_results(protocol, results)

