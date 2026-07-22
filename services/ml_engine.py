import numpy as np 
from sklearn.linear_model import  LinearRegression 

# Example training data
# queue size -> wait time

X = np.array([[1],[2],[3],[4],[5]])
y = np.array([5,10,15,20,25])

model = LinearRegression()
model.fit(X,y)

service_times = [5,6,4,7,9]  #initial data 

def update_service_time(new_time):
    """
    call this when a patient finishes consultation 
    """

    service_times.append(new_time)

def get_average_service_time():
    """
    compute dynamic average consultation time 
    """
    return np.mean(service_times)

def predict_wait_time(queue_size,doctors = 2):
    """
    Predict waiting time using adaptive average time 
    """

    if(doctors <= 0):
        doctors = 1

    avg_time = get_average_service_time()

    estimated_time = (queue_size * avg_time) / doctors 

    return round(estimated_time,2)