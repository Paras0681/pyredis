
# pyredis — Project Specification

## 1. Project Objective

pyredis is a lightweight, in-memory key-value database written in Python.

The goal is to understand how Redis works internally by implementing its core features from scratch.

Unlike traditional databases, pyredis primarily stores data in memory to provide fast read and write operations.

## 2. Protocol

pyredis will use RESP2 (Redis Serialization Protocol) for communication between clients and the server.

RESP defines how commands and responses are encoded and transferred over a connection.

We will implement RESP2 first because it is simpler and sufficient for our initial features.

## 3. Data Structures

pyredis will initially support:

- **Strings:** Store simple text or numeric values.
- **Lists:** Store ordered collections of values.
- **Sets:** Store unique, unordered values.
- **Hashes:** Store field-value pairs.

Python's built-in data structures are used internally.

## 4. Networking

pyredis will run as a TCP server.

Clients connect through TCP sockets and send commands encoded using RESP2.

The server should support multiple clients without requiring a separate server process for each client.

## 5. Persistence

Since pyredis stores data in memory, data will be lost when the server stops.

To prevent this, we will implement Append-Only File (AOF) persistence.

Every write operation will be recorded in a file so that the database can restore its data after restarting.
