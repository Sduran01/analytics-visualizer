from collections import Counter, defaultdict

#calcualte the iou for the predicted and label columns or labels

def iou(pred, label)->float:
    
    pred = set(pred)
    label = set(label)
    
    if not pred and not label:
        return 1.0

    intersection = pred.intersection(label)
    union = pred.union(label) 

    return len(intersection)/(len(union))

def precision(pred, label)->float:
    pred = set(pred)
    label = set(label)
    if not pred:
        return 1.0 if not label else 0.0
    intersection = pred.intersection(label)

    return len(intersection)/len(pred)

def recall(pred, label)->float:
    pred = set(pred)
    label = set(label)
    if not label:
        return 1.0 if not pred else 0.0

    intersection = pred.intersection(label)

    return len(intersection)/len(label)
    

def accuracy(predicted_result: list[Counter], label_result:list[Counter])->float:
    if predicted_result is None or label_result is None:
        raise ValueError('you must provide a predicted_result and  lable_result')
    
    if len(predicted_result) != len(label_result):
        raise ValueError("length mismatch")
    true_positive = 0

    for pred, label in zip(predicted_result, label_result):
        if pred == label:
            true_positive += 1

    accuracy = true_positive/len(predicted_result)
    return accuracy