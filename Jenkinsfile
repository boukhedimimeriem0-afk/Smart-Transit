pipeline {
    agent any

    stages {
        stage('Test Booking') {
            steps {
                sh '''
                    docker run --rm \
                      -v "$WORKSPACE/booking-service:/app" \
                      -w /app \
                      python:3.12-slim \
                      sh -c "pip install --no-cache-dir -r requirements.txt && pytest -v"
                '''
            }
        }

        stage('Test Validation') {
            steps {
                sh '''
                    docker run --rm \
                      -v "$WORKSPACE/validation-service:/app" \
                      -w /app \
                      python:3.12-slim \
                      sh -c "pip install --no-cache-dir -r requirements.txt && pytest -v"
                '''
            }
        }
    }
}
