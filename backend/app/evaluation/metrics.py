#calcualte the iou for the predicted and label columns or labels
def iou_metric(pred, label)->float:
    pred = set(pred)
    label = set(label)

    intersection = pred.intersection(label)
    union = pred.union(label) 

    return len(intersection)/(len(union))
