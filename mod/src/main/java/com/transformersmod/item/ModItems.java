package com.transformersmod.item;

import com.transformersmod.TransformersMod;
import com.transformersmod.block.ModBlocks;
import com.transformersmod.entity.ModEntities;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.item.Tier;
import net.minecraft.world.item.crafting.Ingredient;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.function.Consumer;

public class ModItems {
    public static final DeferredRegister<Item> ITEMS =
            DeferredRegister.create(Registries.ITEM, TransformersMod.MODID);
    public static final DeferredRegister<CreativeModeTab> CREATIVE_TABS =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, TransformersMod.MODID);

    public static final Tier ENERGON_TIER = new Tier() {
        @Override public int getUses() { return 1561; }
        @Override public float getSpeed() { return 9.0f; }
        @Override public float getAttackDamageBonus() { return 3.0f; }
        @Override public int getLevel() { return 4; }
        @Override public int getEnchantmentValue() { return 22; }
        @Override public boolean needsCorrectToolForDrops() { return true; }
        @Override public Ingredient getRepairIngredient() { return Ingredient.of(ENERGON_CRYSTAL.get()); }
    };

    public static final DeferredItem<Item> ENERGON_SHARD = register("energon_shard", () -> new Item(p()));
    public static final DeferredItem<Item> RAW_ENERGON = register("raw_energon", () -> new Item(p()));
    public static final DeferredItem<Item> ENERGON_CRYSTAL = register("energon_crystal", () -> new Item(p()));
    public static final DeferredItem<Item> CYBERTRONIUM_INGOT = register("cybertronium_ingot", () -> new Item(p()));
    public static final DeferredItem<Item> ALLSpark = register("allspark", () -> new Item(p().fireResistant()));
    public static final DeferredItem<Item> TRANSFORMER_CORE = register("transformer_core", () -> new Item(p()));
    public static final DeferredItem<Item> ION_BLASTER = register("ion_blaster",
            () -> new IonBlasterItem(p().stacksTo(1), 8.0f, 12, 3.2f));
    public static final DeferredItem<Item> FUSION_CANNON = register("fusion_cannon",
            () -> new IonBlasterItem(p().stacksTo(1), 22.0f, 35, 2.4f));
    public static final DeferredItem<Item> ENERGON_BLADE = register("energon_blade",
            () -> new net.minecraft.world.item.SwordItem(ENERGON_TIER, 3, -2.4f, p()));
    public static final DeferredItem<Item> DIMENSION_STABILIZER = register("dimension_stabilizer",
            () -> new DimensionStabilizerItem(p().stacksTo(1).fireResistant()));
    public static final DeferredItem<Item> SIDESWIPE_EGG = register("sideswipe_spawn_egg",
            () -> new SpawnEggItem(ModEntities.SIDESWIPE.get(), 0xc0c4cc, 0x8a8f98, p()));
    // BlockItems (mesmo nome do bloco, registro de item separado)
    public static final DeferredItem<net.minecraft.world.item.BlockItem> ENERGON_ORE_ITEM =
            ITEMS.register("energon_ore", () -> new net.minecraft.world.item.BlockItem(ModBlocks.ENERGON_ORE.get(), p()));
    public static final DeferredItem<net.minecraft.world.item.BlockItem> DEEPSLATE_ENERGON_ORE_ITEM =
            ITEMS.register("deepslate_energon_ore", () -> new net.minecraft.world.item.BlockItem(ModBlocks.DEEPSLATE_ENERGON_ORE.get(), p()));
    public static final DeferredItem<net.minecraft.world.item.BlockItem> ENERGON_BLOCK_ITEM =
            ITEMS.register("energon_block", () -> new net.minecraft.world.item.BlockItem(ModBlocks.ENERGON_BLOCK.get(), p()));
    public static final DeferredItem<net.minecraft.world.item.BlockItem> CYBERTRON_METAL_ITEM =
            ITEMS.register("cybertron_metal", () -> new net.minecraft.world.item.BlockItem(ModBlocks.CYBERTRON_METAL.get(), p()));
    public static final DeferredItem<net.minecraft.world.item.BlockItem> CYBERTRON_GROUND_ITEM =
            ITEMS.register("cybertron_ground", () -> new net.minecraft.world.item.BlockItem(ModBlocks.CYBERTRON_GROUND.get(), p()));
    public static final DeferredItem<net.minecraft.world.item.BlockItem> ALLSpark_BLOCK_ITEM =
            ITEMS.register("allspark_block", () -> new net.minecraft.world.item.BlockItem(ModBlocks.ALLSPARK_BLOCK.get(), p()));

    public static final DeferredItem<Item> PROTOFORM_EGG = register("protoform_spawn_egg",
            () -> new SpawnEggItem(ModEntities.PROTOFORM.get(), 0x3a3f4a, 0x7a1010, p()));

    public static final DeferredItem<Item> OPTIMUS_EGG = register("optimus_spawn_egg",
            () -> new SpawnEggItem(ModEntities.OPTIMUS.get(), 0x2440a0, 0xb02020, p()));
    public static final DeferredItem<Item> BUMBLEBEE_EGG = register("bumblebee_spawn_egg",
            () -> new SpawnEggItem(ModEntities.BUMBLEBEE.get(), 0xe8a812, 0x181818, p()));
    public static final DeferredItem<Item> MEGATRON_EGG = register("megatron_spawn_egg",
            () -> new SpawnEggItem(ModEntities.MEGATRON.get(), 0x5a5f6e, 0x8a1010, p()));
    public static final DeferredItem<Item> STARSCREAM_EGG = register("starscream_spawn_egg",
            () -> new SpawnEggItem(ModEntities.STARSCREAM.get(), 0x9aa2b0, 0xa01818, p()));
    public static final DeferredItem<Item> ARCA_EGG = register("arca_spawn_egg",
            () -> new SpawnEggItem(ModEntities.ARCA.get(), 0x8a93a8, 0x2a4a9a, p()));
    public static final DeferredItem<Item> NEMESIS_EGG = register("nemesis_spawn_egg",
            () -> new SpawnEggItem(ModEntities.NEMESIS.get(), 0x3c3f4c, 0x6e1a5a, p()));

    public static final var MAIN_TAB = CREATIVE_TABS.register("main", () -> CreativeModeTab.builder()
            .title(Component.translatable("creativetab.transformersmod.main"))
            .icon(() -> new ItemStack(ALLSPARK.get()))
            .displayItems((params, output) -> {
                output.accept(ALLSPARK.get());
                output.accept(ModBlocks.ALLSPARK_BLOCK.get());
                output.accept(ION_BLASTER.get());
                output.accept(FUSION_CANNON.get());
                output.accept(ENERGON_BLADE.get());
                output.accept(TRANSFORMER_CORE.get());
                output.accept(SIDESWIPE_EGG.get());
                output.accept(PROTOFORM_EGG.get());
                output.accept(OPTIMUS_EGG.get());
                output.accept(BUMBLEBEE_EGG.get());
                output.accept(MEGATRON_EGG.get());
                output.accept(STARSCREAM_EGG.get());
                output.accept(ARCA_EGG.get());
                output.accept(NEMESIS_EGG.get());
                output.accept(DIMENSION_STABILIZER.get());
                output.accept(ENERGON_SHARD.get());
                output.accept(RAW_ENERGON.get());
                output.accept(ENERGON_CRYSTAL.get());
                output.accept(CYBERTRONIUM_INGOT.get());
                output.accept(ModBlocks.ENERGON_ORE.get());
                output.accept(ModBlocks.DEEPSLATE_ENERGON_ORE.get());
                output.accept(ModBlocks.ENERGON_BLOCK.get());
                output.accept(ModBlocks.CYBERTRON_METAL.get());
                output.accept(ModBlocks.CYBERTRON_GROUND.get());
            }).build());

    private static Item.Properties p() { return new Item.Properties(); }
    private static <T extends Item> DeferredItem<T> register(String name, java.util.function.Supplier<T> item) {
        return ITEMS.register(name, item);
    }

}
