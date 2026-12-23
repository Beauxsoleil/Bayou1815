#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "LakeBorgne.generated.h"

UCLASS()
class ALakeBorgne : public AActor {
    GENERATED_BODY()
public:
    ALakeBorgne();
    virtual void BeginPlay() override;
    void Advance(float Dt,FVector Eye);
    void Chapter(int Direction);
    double Deck(FVector P) const;
    bool Obstacle(FVector P) const;
    bool Hull(FVector P) const;
    FString Phase() const;
    struct Vessel { int Number; double X,Y,End; };
    static const Vessel Line[5];
    static const double Marks[5];
    double Minute=0;
    bool Paused=true,Journal=false,Labels=false;
    int View=0,Station=-1;
    FVector DeckStation();
    double MaxGripError=0;
private:
    int ViewIndex=-1;
    UPROPERTY() TArray<TObjectPtr<class UInstancedStaticMeshComponent>> Models;
    UPROPERTY() TArray<TObjectPtr<class UStaticMeshComponent>> Clouds;
    UPROPERTY() TArray<TObjectPtr<class UMaterialInstanceDynamic>> Smoke;
    UPROPERTY() TObjectPtr<class USoundWave> Report;
    UPROPERTY() TObjectPtr<class USoundWave> Volley;
    UPROPERTY() TArray<TObjectPtr<class UStaticMeshComponent>> Wakes;
    UPROPERTY() TArray<TObjectPtr<class UMaterialInstanceDynamic>> Foam;
    TArray<FTransform> Parts[23];
    void FormFleet();
    double Previous=-1;
};
