# Teardown promo

Teardown loads its featured mods over plain HTTP, which makes the feed easy to redirect to a local server.

### how it works

1. the game requests `http://promo.teardowngame.com/promo.php?version=x.x.x`
2. the server replies with a link to an archive: `http://promo.teardowngame.com/YY-MM-DD.zip`
3. the game downloads and extracts the archive, also over plain HTTP

### how to use

you'll need `go-task`, `zip`, and `python3`

1. build the payload:

   ```sh
   go-task
   ```

2. start the fake server:

   ```sh
   sudo go-task serve
   ```

3. edit your `/etc/hosts`:

   ```text
   127.0.0.1 promo.teardowngame.com
   ```

4. launch the game and check the featured mods page

### notes

- the whole flow relies on the endpoint being served over plain HTTP
- stops working as soon as the feed moves to HTTPS
