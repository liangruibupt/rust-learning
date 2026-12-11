use axum::{body::Body, http::{Request, StatusCode}};
use http_body_util::BodyExt;
use serde_json::{json, Value};
use tower::ServiceExt;

async fn call(app: &axum::Router, method: &str, uri: &str, body: Option<&str>) -> (StatusCode, Value) {
    let req = Request::builder()
        .method(method)
        .uri(uri)
        .header("content-type", "application/json")
        .body(Body::from(body.unwrap_or("").to_string()))
        .unwrap();
    let resp = app.clone().oneshot(req).await.unwrap();
    let status = resp.status();
    let bytes = resp.into_body().collect().await.unwrap().to_bytes();
    let v = serde_json::from_slice(&bytes).unwrap_or(Value::Null);
    (status, v)
}

#[tokio::test]
async fn crud_roundtrip() {
    let app = items_api::app();
    assert_eq!(call(&app, "GET", "/health", None).await, (StatusCode::OK, json!({"status": "ok"})));
    let (s, v) = call(&app, "POST", "/items", Some(r#"{"name":"pen","price":3}"#)).await;
    assert_eq!((s, v), (StatusCode::CREATED, json!({"id": 1, "name": "pen", "price": 3})));
    let (s, v) = call(&app, "PUT", "/items/1", Some(r#"{"name":"ink","price":9}"#)).await;
    assert_eq!((s, v), (StatusCode::OK, json!({"id": 1, "name": "ink", "price": 9})));
    let (_, v) = call(&app, "GET", "/items", None).await;
    assert_eq!(v, json!([{"id": 1, "name": "ink", "price": 9}]));
    assert_eq!(call(&app, "DELETE", "/items/1", None).await.0, StatusCode::NO_CONTENT);
    assert_eq!(call(&app, "GET", "/items/1", None).await.0, StatusCode::NOT_FOUND);
}

#[tokio::test]
async fn validation_is_400() {
    let app = items_api::app();
    for body in [r#"{"name":"","price":1}"#, r#"{"name":"a","price":-1}"#, r#"{"name":"a","price":"1"}"#, "nope"] {
        assert_eq!(call(&app, "POST", "/items", Some(body)).await.0, StatusCode::BAD_REQUEST, "{body}");
    }
    assert_eq!(call(&app, "GET", "/cpu?n=0", None).await.0, StatusCode::BAD_REQUEST);
}

#[tokio::test]
async fn cpu_counts_primes() {
    let app = items_api::app();
    let (s, v) = call(&app, "GET", "/cpu?n=100", None).await;
    assert_eq!((s, v), (StatusCode::OK, json!({"n": 100, "primes": 25})));
    assert_eq!(items_api::count_primes(1000), 168);
}
