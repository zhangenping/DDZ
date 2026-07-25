CREATE TABLE "users" (
    "id" BIGSERIAL NOT NULL,
    "user_id" VARCHAR(32) NOT NULL,
    "nickname" VARCHAR(32) NOT NULL,
    "coin" BIGINT NOT NULL DEFAULT 1000,
    "guest_key" VARCHAR(64),
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP(3) NOT NULL,
    CONSTRAINT "users_pkey" PRIMARY KEY ("id")
);

CREATE TABLE "matches" (
    "id" BIGSERIAL NOT NULL,
    "room_id" VARCHAR(32) NOT NULL,
    "mode" VARCHAR(16) NOT NULL DEFAULT 'classic',
    "landlord_seat" SMALLINT,
    "bid" SMALLINT,
    "winner_side" VARCHAR(16),
    "multiplier" INTEGER NOT NULL DEFAULT 1,
    "started_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "ended_at" TIMESTAMP(3),
    "status" VARCHAR(16) NOT NULL DEFAULT 'playing',
    CONSTRAINT "matches_pkey" PRIMARY KEY ("id")
);

CREATE TABLE "match_players" (
    "id" BIGSERIAL NOT NULL,
    "match_id" BIGINT NOT NULL,
    "user_id" VARCHAR(32) NOT NULL,
    "seat" SMALLINT NOT NULL,
    "is_landlord" BOOLEAN NOT NULL DEFAULT false,
    "is_bot" BOOLEAN NOT NULL DEFAULT false,
    "coin_delta" BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT "match_players_pkey" PRIMARY KEY ("id")
);

CREATE TABLE "coin_ledgers" (
    "id" BIGSERIAL NOT NULL,
    "user_id" VARCHAR(32) NOT NULL,
    "match_id" BIGINT,
    "delta" BIGINT NOT NULL,
    "balance_after" BIGINT NOT NULL,
    "reason" VARCHAR(32) NOT NULL,
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT "coin_ledgers_pkey" PRIMARY KEY ("id")
);

CREATE UNIQUE INDEX "users_user_id_key" ON "users"("user_id");
CREATE UNIQUE INDEX "users_guest_key_key" ON "users"("guest_key");
CREATE UNIQUE INDEX "matches_room_id_key" ON "matches"("room_id");
CREATE UNIQUE INDEX "match_players_match_id_seat_key" ON "match_players"("match_id", "seat");
CREATE INDEX "match_players_user_id_idx" ON "match_players"("user_id");
CREATE INDEX "coin_ledgers_user_id_created_at_idx" ON "coin_ledgers"("user_id", "created_at" DESC);

ALTER TABLE "match_players" ADD CONSTRAINT "match_players_match_id_fkey" FOREIGN KEY ("match_id") REFERENCES "matches"("id") ON DELETE RESTRICT ON UPDATE CASCADE;
ALTER TABLE "match_players" ADD CONSTRAINT "match_players_user_id_fkey" FOREIGN KEY ("user_id") REFERENCES "users"("user_id") ON DELETE RESTRICT ON UPDATE CASCADE;
ALTER TABLE "coin_ledgers" ADD CONSTRAINT "coin_ledgers_user_id_fkey" FOREIGN KEY ("user_id") REFERENCES "users"("user_id") ON DELETE RESTRICT ON UPDATE CASCADE;
ALTER TABLE "coin_ledgers" ADD CONSTRAINT "coin_ledgers_match_id_fkey" FOREIGN KEY ("match_id") REFERENCES "matches"("id") ON DELETE SET NULL ON UPDATE CASCADE;
