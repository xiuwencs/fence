# -*- coding: utf-8 -*-

import csv
from collections import Counter
from statistics import mean


# ==========================================
# 1. Fixed-width length-field ground truth
# ==========================================

FIXED_FIELD_GT = {
    "NBSS": (1, 3),
    "STUN": (2, 2),
    "TLS": (3, 2),
    "gh0st": (5, 4),
    "DNP3": (2, 1),
    "MODBUS": (4, 2),
    "Omron": (4, 4),
    "S7comm-plus": (2, 2),
    "SNMP": (1, 1),
}


# ==========================================
# 2. Generate fixed-width ground truth
# ==========================================

def build_fixed_ground_truth(protocol, message_ids):
    """
    Generate message-level ground truth for
    fixed-width length fields.
    """

    if protocol not in FIXED_FIELD_GT:
        raise ValueError(
            f"Unsupported fixed-width protocol: {protocol}"
        )

    field = FIXED_FIELD_GT[protocol]

    return {
        message_id: [field]
        for message_id in message_ids
    }


# ==========================================
# 3. Load message-level ground truth
# ==========================================

def load_ground_truth(csv_file):
    """
    CSV columns:
    message_id, offset, length

    Empty offset and length indicate that
    the message contains no target field.
    """

    ground_truth = {}

    with open(
        csv_file,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:
            message_id = int(row["message_id"])

            ground_truth.setdefault(message_id, [])

            if row["offset"] == "" and row["length"] == "":
                continue

            offset = int(row["offset"])
            length = int(row["length"])

            if offset < 0 or length <= 0:
                raise ValueError(
                    f"Invalid ground truth: {row}"
                )

            ground_truth[message_id].append(
                (offset, length)
            )

    return ground_truth


# ==========================================
# 4. Calculate evaluation metrics
# ==========================================

def calculate_metrics(tp, fp, fn):

    precision = (
        tp / (tp + fp)
        if tp + fp > 0 else 0.0
    )

    recall = (
        tp / (tp + fn)
        if tp + fn > 0 else 0.0
    )

    f1_score = (
        2 * tp / (2 * tp + fp + fn)
        if 2 * tp + fp + fn > 0 else 0.0
    )

    return {
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "Precision": precision,
        "Recall": recall,
        "F1-score": f1_score
    }

def get_mqtt_ground_truth(message):

    for i in range(1, 5):

        if i >= len(message):
            raise ValueError("Incomplete MQTT length field")

        if message[i] & 0x80 == 0:

            return 1, i

    raise ValueError("Invalid MQTT Remaining Length")


def get_websocket_ground_truth(message):

    if len(message) < 2:
        raise ValueError("Incomplete WebSocket header")

    payload_length = message[1] & 0x7F

    if payload_length <= 125:
        field_length = 1

    elif payload_length == 126:
        field_length = 3

    else:
        field_length = 9

    if len(message) < 1 + field_length:
        raise ValueError("Incomplete WebSocket length field")

    return 1, field_length


def build_variable_ground_truth(protocol, import_data):

    ground_truth = {}

    for message_id, item in enumerate(import_data):

        if isinstance(item, list):
            hex_string = ''.join(item)
        else:
            hex_string = item

        message = bytes.fromhex(hex_string)

        if protocol.lower() == "mqtt":

            field = get_mqtt_ground_truth(message)

        elif protocol.lower() in ("websocket", "websoc"):

            field = get_websocket_ground_truth(message)

        else:
            raise ValueError(
                f"Unsupported protocol: {protocol}"
            )

        ground_truth[message_id] = [field]

    distribution = Counter(
        fields[0] for fields in ground_truth.values()
    )

    print(f"Ground truth distribution: {distribution}")
    print(f"Total messages: {len(ground_truth)}")

    return ground_truth
# ==========================================
# 5. Message-level field evaluation
# ==========================================

def evaluate_fields(predictions, ground_truth):
    """
    predictions:
        {
            message_id: [(offset, length), ...]
        }

    ground_truth:
        {
            message_id: [(offset, length), ...]
        }

    A field matches only when both its offset
    and length match the ground truth.
    """

    tp = 0
    fp = 0
    fn = 0

    unknown_ids = set(predictions) - set(ground_truth)

    if unknown_ids:
        raise ValueError(
            f"Missing annotations for message IDs: "
            f"{sorted(unknown_ids)[:10]}"
        )

    for message_id, true_fields in ground_truth.items():

        predicted_fields = predictions.get(
            message_id, []
        )

        pred_counter = Counter(predicted_fields)
        true_counter = Counter(true_fields)

        matched = pred_counter & true_counter

        matched_count = sum(matched.values())

        tp += matched_count

        fp += len(predicted_fields) - matched_count

        fn += len(true_fields) - matched_count

    return calculate_metrics(tp, fp, fn)



# ==========================================
# 6. Macro-average
# ==========================================

def calculate_macro_average(results):
    """
    Each result represents one trace or protocol.
    """

    if not results:
        raise ValueError("No evaluation results.")

    metrics = [
        "Precision",
        "Recall",
        "F1-score"
    ]

    return {
        metric: mean(
            result[metric] for result in results
        )
        for metric in metrics
    }


# ==========================================
# 7. Print results
# ==========================================

def print_results(protocol, results):

    print(f"\nProtocol: {protocol}")

    for key, value in results.items():

        if key not in ("TP", "FP", "FN"):

            print(f"{key}: {value:.3f}")


# ==========================================
# 8. Save results
# ==========================================

def save_results(output_file, results):

    fieldnames = [
        "Trace",
        "TP",
        "FP",
        "FN",
        "Precision",
        "Recall",
        "F1-score"
    ]

    with open(
        output_file,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(results)

