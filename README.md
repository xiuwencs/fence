# FENCE

FENCE is a tool for extracting length fields from unknown binary
network protocols. It supports both fixed-width and variable-width
length fields in pre-segmented application-layer messages.

## Requirements

The experiments were conducted using Python 3.10.
Install the required dependencies using:

```bash
pip install -r requirements.txt
```

## Project Structure

```text
FENCE/
├── code/
│   ├── main.py
│   ├── Import_hex.py
│   ├── LengthByteAssociationRecognition.py
│   ├── VariableFieldExtraction.py
│   ├── LengthFieldExtraction.py
│   └── Evaluation.py
├── dataset/
├── requirements.txt
└── README.md
```

## Data Preprocessing

FENCE accepts protocol traces in PCAP or PCAPNG format.
Each extracted input unit is assumed to represent a complete
application-layer message.

Messages are represented as numerical byte sequences. For clustering,
shorter messages are right-padded with zero-valued bytes to obtain
fixed-dimensional feature vectors. No additional normalization is
applied.

The clustering results are mapped back to the corresponding
original, unpadded messages for subsequent analysis.

## Parameter Settings

The default experimental settings are listed below.

| Parameter | Value |
|---|---|
| NMI threshold | 0.95 |
| Entropy-difference threshold | 1.0 |
| Clustering-refinement threshold | 10 |
| Gaussian-filter parameter | 0.6 |
| Initial number of X-means clusters | 2 |
| Maximum number of X-means clusters | 20 |
| X-means tolerance | 0.001 |
| X-means splitting criterion | BIC |
| Candidate K-means cluster numbers | 6, 7, 8 |
| K-means random seed | 0 |

The number of clusters in the K-means refinement stage is
selected using the silhouette coefficient.

## Random Initialization

X-means is initialized with two k-means++ centers using
the default random-state setting of the implementation.
The second-stage K-means procedure uses k-means++
initialization with a fixed random seed of 0.

For the message-aggregation experiment, random seeds
1, 2, and 3 are used while keeping all other experimental
settings fixed. Results are reported as means and sample
standard deviations across the three runs.

## Usage

Enter the `code` directory and run:

```bash
cd code
python main.py --protocol pcapfilename
```

## Output

The program reports the inferred length-field type, byte offset,
and field width.

### Fixed-Width Length Field

For fixed-width length fields, the program reports the inferred
offset and field width for each evaluated cluster.

### Variable-Width Length Field

For variable-width length fields, the program reports the inferred
offset and field widths for the corresponding message groups.

### No Length Field

If no length field is identified, the program reports that no
length field has been detected.

## Evaluation

The `Evaluation.py` module computes Precision, Recall, and F1-score
using message-level field instances.

Each field is represented by its zero-based byte offset and length
in bytes. Predictions are matched against the ground truth within
the same message.

- True Positive (TP): Both the predicted offset and length exactly
  match a ground-truth field.
- False Positive (FP): A predicted field remains unmatched.
- False Negative (FN): A ground-truth field remains unmatched.

Each ground-truth field can be matched at most once.

For each trace, TP, FP, and FN are aggregated across all evaluated
message-level field instances before computing the following metrics:

```text
Precision = TP / (TP + FP)
Recall    = TP / (TP + FN)
F1-score  = 2 × Precision × Recall / (Precision + Recall)
```

The evaluation output includes:

```text
Protocol:
Precision:
Recall:
F1-score:
```

## Experimental Settings

The length-field comparison in Table II covers 13 traces from
11 protocols containing length fields.

For ablation and parameter sensitivity experiments, one trace is
used per protocol. When multiple traces are available, the larger
trace is selected, namely DNP3_636 and MODBUS_4342.

Table II reports unweighted macro-averages over the applicable
traces. The ablation and sensitivity analyses report unweighted
macro-averages over the evaluated protocols.

Leave-one-protocol-out (LOPO) validation covers all 11 protocols
containing length fields. In each fold, ten protocols are used
for threshold selection, and the remaining protocol is held out
for evaluation.