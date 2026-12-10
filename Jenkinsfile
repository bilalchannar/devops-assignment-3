/* Jenkins Declarative Pipeline — COMSATS CSC336 Assignment 3.
 *
 * Stages: Lint -> Build -> Containerized Deployment (app + MySQL) ->
 *         Containerized Selenium Testing (JUnit report) -> Email notification
 * Triggered automatically by a GitHub webhook on every push.
 *
 * Prerequisites on the Jenkins (EC2) host: Docker Engine, and the Jenkins
 * user able to run docker commands. Required plugins: Git, Pipeline,
 * Docker Pipeline, JUnit, Email Extension. SMTP must be configured under
 * Manage Jenkins -> System -> Extended E-mail Notification.
 */
pipeline {
    agent any

    environment {
        APP_IMAGE     = 'notes-app'
        DB_IMAGE      = 'mysql:8.0'
        TEST_IMAGE    = 'notes-selenium'
        NETWORK       = 'notes-net'
        DB_CONTAINER  = 'notes-db'
        APP_CONTAINER = 'notes-app'
        DB_PASSWORD   = 'devops123'
        DB_NAME       = 'notesdb'
        // Email for pipeline notifications (success + failure).
        NOTIFY_EMAIL  = 'bilalchannar01@gmail.com'
    }

    options {
        timestamps()
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Code Linting') {
            steps {
                sh '''
                    python3 -m venv .venv-lint
                    .venv-lint/bin/pip install --quiet flake8
                    # Fail the build on real syntax errors / undefined names.
                    .venv-lint/bin/flake8 app --count --select=E9,F
                    # Full report (style issues included) for the record.
                    .venv-lint/bin/flake8 app --count --exit-zero --statistics | tee lint-report.txt
                '''
            }
        }

        stage('Code Build') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install --quiet -r app/requirements.txt
                    .venv/bin/python -m compileall app
                    echo "Build OK: dependencies installed, sources compile."
                '''
            }
        }

        stage('Containerized Deployment') {
            steps {
                sh '''
                    set -e
                    docker rm -f ${APP_CONTAINER} ${DB_CONTAINER} || true
                    docker network create ${NETWORK} || true

                    # --- Database server in its own container ---
                    docker run -d --name ${DB_CONTAINER} --network ${NETWORK} \
                        -e MYSQL_ROOT_PASSWORD=${DB_PASSWORD} \
                        -e MYSQL_DATABASE=${DB_NAME} \
                        ${DB_IMAGE}

                    # Wait until MySQL accepts connections (first init can be slow).
                    for i in $(seq 1 60); do
                        if docker exec ${DB_CONTAINER} mysqladmin ping -h localhost -uroot -p${DB_PASSWORD} --silent; then
                            echo "MySQL is up."
                            break
                        fi
                        sleep 2
                    done

                    # --- Application image + container on the same network ---
                    docker build -t ${APP_IMAGE} ./app
                    docker run -d --name ${APP_CONTAINER} --network ${NETWORK} \
                        -e DB_HOST=${DB_CONTAINER} \
                        -e DB_USER=root \
                        -e DB_PASSWORD=${DB_PASSWORD} \
                        -e DB_NAME=${DB_NAME} \
                        -p 5000:5000 \
                        ${APP_IMAGE}

                    # Verify the app answers on its designated port.
                    for i in $(seq 1 30); do
                        if curl -fsS http://localhost:5000/health; then
                            echo "App is up at http://localhost:5000"
                            break
                        fi
                        sleep 2
                    done
                    curl -fsS http://localhost:5000/health
                '''
            }
        }

        stage('Containerized Selenium Testing') {
            steps {
                sh '''
                    set -e
                    mkdir -p test-reports
                    docker build -t ${TEST_IMAGE} ./tests
                    docker run --rm --network ${NETWORK} \
                        -e APP_URL=http://${APP_CONTAINER}:5000 \
                        -v ${WORKSPACE}/test-reports:/tests/reports \
                        ${TEST_IMAGE}
                '''
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'lint-report.txt, test-reports/report.xml',
                               allowEmptyArchive: true
            junit allowEmptyResults: true, testResults: 'test-reports/report.xml'
            script {
                // A mail failure (e.g. SMTP not configured yet) must not fail the build.
                try {
                    emailext(
                        to: "${NOTIFY_EMAIL}",
                        subject: "Jenkins Build #${env.BUILD_NUMBER} - ${currentBuild.currentResult} - ${env.JOB_NAME}",
                        body: """Build Number: ${env.BUILD_NUMBER}
Status: ${currentBuild.currentResult}
Job: ${env.JOB_NAME}
Build URL: ${env.BUILD_URL}
Selenium test report (report.xml) is attached.""",
                        attachmentsPattern: 'test-reports/report.xml'
                    )
                } catch (Exception e) {
                    echo "Email notification failed (SMTP may be unconfigured): ${e.getMessage()}"
                }
            }
        }
    }
}
