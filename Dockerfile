FROM eclipse-temurin:17-jre
WORKDIR /app
COPY lib/ lib/
COPY target/sca-demo-1.0.0.jar app.jar
USER 10001
ENTRYPOINT ["java", "-cp", "app.jar:lib/*", "com.example.App"]
